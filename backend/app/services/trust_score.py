import math
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import Agent, Detection
from app.config import settings

class TrustScoreService:
    async def calculate_for_agent(self, agent_id: int, db: AsyncSession) -> Any:
        """
        Calculate trust score components for an agent based on their history.
        Returns a TrustScore-like object with calculated signals.
        """
        # Fetch detections for the agent
        result = await db.execute(
            select(Detection).where(Detection.agent_id == agent_id)
        )
        detections = result.scalars().all()

        # Initialize signals
        wash_signal = 0.0
        mev_signal = 0.0
        oracle_signal = 0.0
        sybil_signal = 0.0
        clean_bonus = 0.0

        if not detections:
            # Clean history
            clean_bonus = 0.15 # 15% bonus signal
        else:
            # Aggregate severities by type
            for d in detections:
                severity_ratio = d.severity / 10.0 # 0.0 to 1.0
                if d.detection_type == "wash":
                    wash_signal = max(wash_signal, severity_ratio)
                elif d.detection_type == "mev":
                    mev_signal = max(mev_signal, severity_ratio)
                elif d.detection_type == "oracle":
                    oracle_signal = max(oracle_signal, severity_ratio)
                elif d.detection_type == "sybil":
                    sybil_signal = max(sybil_signal, severity_ratio)
        
        # We need a dummy object to hold the result matching what detection_engine expects
        class ScoreResult:
            def __init__(self, wash, mev, oracle, sybil, clean):
                self.wash_trading_signal = wash
                self.mev_aggression_signal = mev
                self.oracle_anomaly_signal = oracle
                self.sybil_membership_signal = sybil
                self.clean_history_bonus = clean
        
        return ScoreResult(wash_signal, mev_signal, oracle_signal, sybil_signal, clean_bonus)
