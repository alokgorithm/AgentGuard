from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import Agent, TrustScore, Detection, Event
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter(prefix="/agents", tags=["agents"])

class AgentResponse(BaseModel):
    id: int
    nft_id: int
    owner_wallet: str
    registered_at: str
    metadata_uri: str
    linked_wallets: list
    venues: list
    active: bool
    trust_score: Optional[float]
    risk_flags: int

class AgentDetailResponse(AgentResponse):
    detections: list
    events: list
    score_breakdown: dict

@router.get("/", response_model=List[AgentResponse])
async def list_agents(
    min_score: Optional[float] = None,
    max_score: Optional[float] = None,
    risk_only: bool = False,
    db: AsyncSession = Depends(get_db)
):
    query = select(Agent, TrustScore).outerjoin(TrustScore, Agent.nft_id == TrustScore.agent_id)

    if min_score is not None:
        query = query.where(TrustScore.score >= min_score)
    if max_score is not None:
        query = query.where(TrustScore.score <= max_score)
    if risk_only:
        query = query.where(TrustScore.score < 70)

    result = await db.execute(query)
    agents = []

    for agent, ts in result:
        risk_flags = 0
        if ts:
            risk_flags = sum([
                1 if ts.wash_trading_signal > 0 else 0,
                1 if ts.mev_aggression_signal > 0 else 0,
                1 if ts.oracle_anomaly_signal > 0 else 0,
                1 if ts.sybil_membership_signal > 0 else 0
            ])

        agents.append(AgentResponse(
            id=agent.id,
            nft_id=agent.nft_id,
            owner_wallet=agent.owner_wallet,
            registered_at=agent.registered_at.isoformat(),
            metadata_uri=agent.metadata_uri,
            linked_wallets=agent.linked_wallets or [],
            venues=agent.venues or [],
            active=agent.active,
            trust_score=ts.score if ts else 100.0,
            risk_flags=risk_flags
        ))

    return agents

@router.get("/{nft_id}", response_model=AgentDetailResponse)
async def get_agent(nft_id: int, db: AsyncSession = Depends(get_db)):
    agent = await db.execute(select(Agent).where(Agent.nft_id == nft_id))
    agent = agent.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    ts = await db.execute(select(TrustScore).where(TrustScore.agent_id == nft_id))
    ts = ts.scalar_one_or_none()

    detections = await db.execute(
        select(Detection).where(Detection.agent_id == nft_id).order_by(Detection.timestamp.desc()).limit(50)
    )
    detections = detections.scalars().all()

    events = await db.execute(
        select(Event).where(Event.agent_id == nft_id).order_by(Event.timestamp.desc()).limit(100)
    )
    events = events.scalars().all()

    risk_flags = 0
    if ts:
        risk_flags = sum([
            1 if ts.wash_trading_signal > 0 else 0,
            1 if ts.mev_aggression_signal > 0 else 0,
            1 if ts.oracle_anomaly_signal > 0 else 0,
            1 if ts.sybil_membership_signal > 0 else 0
        ])

    return AgentDetailResponse(
        id=agent.id,
        nft_id=agent.nft_id,
        owner_wallet=agent.owner_wallet,
        registered_at=agent.registered_at.isoformat(),
        metadata_uri=agent.metadata_uri,
        linked_wallets=agent.linked_wallets or [],
        venues=agent.venues or [],
        active=agent.active,
        trust_score=ts.score if ts else 100.0,
        risk_flags=risk_flags,
        detections=[{
            "id": d.id,
            "type": d.detection_type,
            "severity": d.severity,
            "evidence": d.evidence[:200] + "..." if len(d.evidence) > 200 else d.evidence,
            "timestamp": d.timestamp.isoformat(),
            "confirmed": d.confirmed
        } for d in detections],
        events=[{
            "tx_hash": e.tx_hash,
            "venue": e.venue,
            "action": e.action,
            "token_pair": e.token_pair,
            "amount": e.amount,
            "block": e.block_number,
            "timestamp": e.timestamp.isoformat()
        } for e in events],
        score_breakdown={
            "wash_trading": ts.wash_trading_signal if ts else 0,
            "mev_aggression": ts.mev_aggression_signal if ts else 0,
            "oracle_anomaly": ts.oracle_anomaly_signal if ts else 0,
            "sybil_membership": ts.sybil_membership_signal if ts else 0,
            "clean_history": ts.clean_history_bonus if ts else 0
        }
    )
