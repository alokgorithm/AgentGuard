from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import Agent, TrustScore
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])

class LeaderboardEntry(BaseModel):
    rank: int
    nft_id: int
    owner_wallet: str
    trust_score: float
    risk_flags: int
    update_count: int
    last_updated: str

@router.get("/", response_model=List[LeaderboardEntry])
async def get_leaderboard(
    sort: str = "score_desc",
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    query = select(Agent, TrustScore).outerjoin(TrustScore, Agent.nft_id == TrustScore.agent_id)

    if sort == "score_desc":
        query = query.order_by(TrustScore.score.desc().nullslast())
    elif sort == "score_asc":
        query = query.order_by(TrustScore.score.asc().nullsfirst())
    elif sort == "risk_desc":
        query = query.order_by(TrustScore.score.asc().nullsfirst())

    query = query.limit(limit)
    result = await db.execute(query)

    entries = []
    for rank, (agent, ts) in enumerate(result, 1):
        risk_flags = 0
        if ts:
            risk_flags = sum([
                1 if ts.wash_trading_signal > 0 else 0,
                1 if ts.mev_aggression_signal > 0 else 0,
                1 if ts.oracle_anomaly_signal > 0 else 0,
                1 if ts.sybil_membership_signal > 0 else 0
            ])

        entries.append(LeaderboardEntry(
            rank=rank,
            nft_id=agent.nft_id,
            owner_wallet=agent.owner_wallet,
            trust_score=ts.score if ts else 100.0,
            risk_flags=risk_flags,
            update_count=ts.update_count if ts else 0,
            last_updated=ts.last_updated.isoformat() if ts else agent.registered_at.isoformat()
        ))

    return entries

@router.get("/stats")
async def get_leaderboard_stats(db: AsyncSession = Depends(get_db)):
    total_agents = await db.execute(select(func.count(Agent.id)))
    total_agents = total_agents.scalar()

    avg_score = await db.execute(select(func.avg(TrustScore.score)))
    avg_score = avg_score.scalar() or 0

    flagged_agents = await db.execute(select(func.count(TrustScore.id)).where(TrustScore.score < 70))
    flagged_agents = flagged_agents.scalar()

    return {
        "total_agents": total_agents,
        "average_score": round(avg_score, 2),
        "flagged_agents": flagged_agents,
        "healthy_percentage": round((total_agents - flagged_agents) / total_agents * 100, 1) if total_agents else 0
    }
