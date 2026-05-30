"""Seed demo data for hackathon presentation."""

import asyncio
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session, init_db
from app.models import Agent, Event, Detection, TrustScore, SybilCluster

async def seed():
    await init_db()

    async with async_session() as db:
        # Create demo agents
        agents = [
            Agent(nft_id=1, owner_wallet="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb", 
                  registered_at=datetime.utcnow() - timedelta(days=30), 
                  metadata_uri="ipfs://agent1", linked_wallets=["0x742d...", "0x8a3b..."], 
                  venues=["Merchant Moe", "Agni Finance"], active=True),
            Agent(nft_id=2, owner_wallet="0x8a3bF1a9bC4D2eF3a8C5d6E7F8a9B0c1D2e3F4a", 
                  registered_at=datetime.utcnow() - timedelta(days=25),
                  metadata_uri="ipfs://agent2", linked_wallets=["0x8a3b..."],
                  venues=["Merchant Moe"], active=True),
            Agent(nft_id=3, owner_wallet="0x1f4eA5B6c7D8E9F0a1B2C3D4E5F6A7B8C9D0E1F", 
                  registered_at=datetime.utcnow() - timedelta(days=20),
                  metadata_uri="ipfs://agent3", linked_wallets=["0x1f4e...", "0x3c5d..."],
                  venues=["Fluxion", "Agni Finance"], active=True),
            Agent(nft_id=4, owner_wallet="0x3c5dE6F7a8B9C0D1E2F3A4B5C6D7E8F9A0B1C2D", 
                  registered_at=datetime.utcnow() - timedelta(days=15),
                  metadata_uri="ipfs://agent4", linked_wallets=["0x3c5d..."],
                  venues=["Merchant Moe"], active=True),
            Agent(nft_id=5, owner_wallet="0x9a2bC3D4E5F6A7B8C9D0E1F2A3B4C5D6E7F8A9B", 
                  registered_at=datetime.utcnow() - timedelta(days=10),
                  metadata_uri="ipfs://agent5", linked_wallets=["0x9a2b...", "0x742d..."],
                  venues=["Fluxion"], active=True),
        ]

        for agent in agents:
            db.add(agent)

        await db.commit()

        # Create demo events
        events = []
        base_time = datetime.utcnow() - timedelta(days=7)

        for i in range(100):
            agent_id = (i % 5) + 1
            events.append(Event(
                tx_hash=f"0x{abs(hash(str(i))) % (16**64):064x}",
                agent_id=agent_id,
                venue=["Merchant Moe", "Agni Finance", "Fluxion"][i % 3],
                action=["swap", "mint", "burn", "transfer"][i % 4],
                token_pair=["MNT/USDC", "MNT/WETH", "USDC/WETH"][i % 3],
                amount=1000 + (i * 50),
                price=1.5 + (i * 0.01),
                block_number=12345000 + i,
                timestamp=base_time + timedelta(minutes=i * 10),
                raw_data={"gas": 150000 + i * 1000}
            ))

        for event in events:
            db.add(event)

        await db.commit()

        # Create demo detections
        detections = [
            Detection(
                detection_id="0x" + "a" * 64,
                agent_id=1,
                detection_type="wash",
                severity=6.5,
                evidence='{"round_trips": 5, "wash_volume": 5000, "total_volume": 15000, "ratio": 0.33}',
                evidence_uri="ipfs://agentguard/detect1",
                llm_report="Wash trading detected: 5 round-trip transactions on MNT/USDC within 12 minutes. Volume inflation ratio of 33% significantly above baseline.",
                block_number=12345600,
                timestamp=datetime.utcnow() - timedelta(days=2),
                confirmed=True
            ),
            Detection(
                detection_id="0x" + "b" * 64,
                agent_id=3,
                detection_type="mev",
                severity=8.0,
                evidence='{"pattern": "sandwich", "victim_tx": "0xabc", "profit_ratio": 0.15}',
                evidence_uri="ipfs://agentguard/detect2",
                llm_report="Sandwich attack detected: Agent front-ran and back-ran victim transaction on Merchant Moe. Extracted 15% profit from price impact.",
                block_number=12345650,
                timestamp=datetime.utcnow() - timedelta(days=1),
                confirmed=True
            ),
            Detection(
                detection_id="0x" + "c" * 64,
                agent_id=5,
                detection_type="sybil",
                severity=7.5,
                evidence='{"cluster_id": "sybil_1", "shared_wallets": ["0x742d..."], "confidence": 0.95}',
                evidence_uri="ipfs://agentguard/detect3",
                llm_report="Sybil cluster detected: Agent #5 shares wallet 0x742d... with Agent #1. High confidence clustering suggests coordinated control.",
                block_number=12345700,
                timestamp=datetime.utcnow() - timedelta(hours=12),
                confirmed=True
            ),
        ]

        for det in detections:
            db.add(det)

        await db.commit()

        # Create demo trust scores
        scores = [
            TrustScore(agent_id=1, score=72.5, wash_trading_signal=0.65, mev_aggression_signal=0.0,
                       oracle_anomaly_signal=0.0, sybil_membership_signal=0.0, clean_history_bonus=0.05,
                       last_updated=datetime.utcnow() - timedelta(days=1), update_count=5),
            TrustScore(agent_id=2, score=94.0, wash_trading_signal=0.0, mev_aggression_signal=0.0,
                       oracle_anomaly_signal=0.0, sybil_membership_signal=0.0, clean_history_bonus=0.15,
                       last_updated=datetime.utcnow() - timedelta(days=2), update_count=3),
            TrustScore(agent_id=3, score=58.0, wash_trading_signal=0.0, mev_aggression_signal=0.80,
                       oracle_anomaly_signal=0.0, sybil_membership_signal=0.0, clean_history_bonus=0.05,
                       last_updated=datetime.utcnow() - timedelta(hours=6), update_count=8),
            TrustScore(agent_id=4, score=88.5, wash_trading_signal=0.0, mev_aggression_signal=0.0,
                       oracle_anomaly_signal=0.10, sybil_membership_signal=0.0, clean_history_bonus=0.10,
                       last_updated=datetime.utcnow() - timedelta(days=3), update_count=4),
            TrustScore(agent_id=5, score=45.0, wash_trading_signal=0.0, mev_aggression_signal=0.0,
                       oracle_anomaly_signal=0.0, sybil_membership_signal=0.75, clean_history_bonus=0.0,
                       last_updated=datetime.utcnow() - timedelta(hours=2), update_count=2),
        ]

        for score in scores:
            db.add(score)

        await db.commit()

        # Create demo Sybil cluster
        cluster = SybilCluster(
            cluster_id="sybil_demo_001",
            member_agent_ids=[1, 5],
            confidence=0.95,
            shared_wallets=["0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"],
            detected_at=datetime.utcnow() - timedelta(days=1)
        )
        db.add(cluster)
        await db.commit()

        print("Demo data seeded successfully!")
        print("Agents: 5 | Events: 100 | Detections: 3 | Scores: 5 | Clusters: 1")

if __name__ == "__main__":
    asyncio.run(seed())
