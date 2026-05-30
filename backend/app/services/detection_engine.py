import asyncio
from datetime import datetime, timedelta
from typing import List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import Event, Detection, TrustScore, Agent, SybilCluster
from app.database import async_session
from app.config import settings
from app.detectors.wash_trading import WashTradingDetector
from app.detectors.mev_detector import MEVDetector
from app.detectors.oracle_detector import OracleDetector
from app.detectors.sybil_detector import SybilDetector
from app.services.llm_reporter import LLMReporter
from app.services.trust_score import TrustScoreService
from app.services.onchain_writeback import OnChainWriteback
import json
import hashlib

class DetectionEngine:
    def __init__(self):
        self.wash_detector = WashTradingDetector(settings.WASH_TRADE_THRESHOLD)
        self.mev_detector = MEVDetector(settings.MEV_SEVERITY_THRESHOLD)
        self.oracle_detector = OracleDetector(settings.ORACLE_DEVIATION_THRESHOLD)
        self.sybil_detector = SybilDetector(settings.SYBIL_CLUSTER_THRESHOLD)
        self.llm = LLMReporter()
        self.trust_service = TrustScoreService()
        self.writeback = OnChainWriteback()
        self.running = False

    async def run_cycle(self):
        async with async_session() as db:
            # Get recent events (last 24h)
            since = datetime.utcnow() - timedelta(hours=24)

            events_result = await db.execute(
                select(Event).where(Event.timestamp >= since)
            )
            events = events_result.scalars().all()

            event_dicts = [{
                'agent_id': e.agent_id,
                'venue': e.venue,
                'action': e.action,
                'token_pair': e.token_pair,
                'amount': e.amount,
                'price': e.price,
                'tx_hash': e.tx_hash,
                'block_number': e.block_number,
                'timestamp': e.timestamp.isoformat()
            } for e in events]

            # Run detectors
            all_detections = []

            # Wash trading
            wash = self.wash_detector.detect(event_dicts)
            all_detections.extend(wash)

            # MEV
            mev = self.mev_detector.detect(event_dicts)
            all_detections.extend(mev)

            # Oracle — build simulated reference feeds from event median prices
            price_feeds = self._build_price_feeds(event_dicts)
            oracle = self.oracle_detector.detect(event_dicts, price_feeds)
            all_detections.extend(oracle)

            # Sybil (needs agent profiles)
            agents_result = await db.execute(select(Agent))
            agents = agents_result.scalars().all()
            agent_dicts = [{
                'nft_id': a.nft_id,
                'owner_wallet': a.owner_wallet,
                'linked_wallets': a.linked_wallets or []
            } for a in agents]

            sybil_clusters = self.sybil_detector.detect(agent_dicts)

            # Store detections
            for det in all_detections:
                det_id = hashlib.sha256(
                    f"{det['agent_id']}:{det['type']}:{json.dumps(det['evidence'])}".encode()
                ).hexdigest()

                # Generate LLM report
                report = await self.llm.generate_report(
                    det['type'],
                    det['agent_id'],
                    det['severity'],
                    json.dumps(det['evidence'])
                )

                detection = Detection(
                    detection_id=det_id,
                    agent_id=det['agent_id'],
                    detection_type=det['type'],
                    severity=det['severity'],
                    evidence=json.dumps(det['evidence']),
                    evidence_uri=f"ipfs://agentguard/{det_id}",
                    llm_report=report,
                    block_number=det['evidence'].get('block', 0),
                    timestamp=datetime.utcnow(),
                    confirmed=False
                )
                db.add(detection)

                # Write to chain
                tx_hash = await self.writeback.write_detection(
                    det['agent_id'],
                    det['type'],
                    det['severity'],
                    det['evidence'],
                    detection.evidence_uri
                )
                if tx_hash:
                    detection.onchain_tx = tx_hash
                    detection.confirmed = True

            # Store Sybil clusters
            for cluster in sybil_clusters:
                sc = SybilCluster(
                    cluster_id=cluster['cluster_id'],
                    member_agent_ids=cluster['member_agent_ids'],
                    confidence=cluster['confidence'],
                    shared_wallets=cluster['shared_wallets']
                )
                db.add(sc)

                # Add detection for each member
                for member_id in cluster['member_agent_ids']:
                    det_id = hashlib.sha256(
                        f"{member_id}:sybil:{cluster['cluster_id']}".encode()
                    ).hexdigest()

                    report = await self.llm.generate_report(
                        "sybil",
                        member_id,
                        cluster['confidence'] * 10,
                        f"Member of cluster {cluster['cluster_id']} with shared wallets: {cluster['shared_wallets']}"
                    )

                    detection = Detection(
                        detection_id=det_id,
                        agent_id=member_id,
                        detection_type="sybil",
                        severity=cluster['confidence'] * 10,
                        evidence=json.dumps(cluster),
                        evidence_uri=f"ipfs://agentguard/{det_id}",
                        llm_report=report,
                        timestamp=datetime.utcnow()
                    )
                    db.add(detection)

            await db.commit()

            # Recalculate trust scores
            for agent in agents:
                ts = await self.trust_service.calculate_for_agent(agent.nft_id, db)

                # Write score to chain
                await self.writeback.write_trust_score(
                    agent.nft_id,
                    {
                        "wash_trading": ts.wash_trading_signal,
                        "mev_aggression": ts.mev_aggression_signal,
                        "oracle_anomaly": ts.oracle_anomaly_signal,
                        "sybil_membership": ts.sybil_membership_signal,
                        "clean_history": ts.clean_history_bonus
                    }
                )

    async def run(self):
        self.running = True
        while self.running:
            try:
                await self.run_cycle()
                await asyncio.sleep(300)  # Run every 5 minutes
            except Exception as e:
                print(f"Detection engine error: {e}")
                await asyncio.sleep(60)

    def _build_price_feeds(self, events: List[Dict]) -> Dict[str, List[Dict]]:
        """Build simulated oracle reference feeds from event median prices.

        For each token pair observed in the event stream, compute the median
        price then emit a TWAP-style time series so the oracle detector has
        realistic reference data to compare individual trades against.
        """
        from collections import defaultdict
        from statistics import median

        pair_prices: Dict[str, list] = defaultdict(list)
        pair_times: Dict[str, list] = defaultdict(list)

        for e in events:
            if e.get("price") and e.get("token_pair"):
                pair_prices[e["token_pair"]].append(float(e["price"]))
                pair_times[e["token_pair"]].append(e["timestamp"])

        feeds: Dict[str, List[Dict]] = {}
        for pair, prices in pair_prices.items():
            med = median(prices)
            timestamps = sorted(pair_times[pair])
            # Generate TWAP snapshots at each observed timestamp
            feeds[pair] = [
                {"timestamp": ts, "price": med}
                for ts in timestamps
            ]
        return feeds

    def stop(self):
        self.running = False
