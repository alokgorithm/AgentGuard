from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import Detection, SybilCluster
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter(prefix="/detections", tags=["detections"])

class DetectionResponse(BaseModel):
    id: int
    detection_id: str
    agent_id: int
    detection_type: str
    severity: float
    evidence: str
    timestamp: str
    confirmed: bool

@router.get("/", response_model=List[DetectionResponse])
async def list_detections(
    agent_id: Optional[int] = None,
    detection_type: Optional[str] = None,
    min_severity: Optional[float] = None,
    confirmed: Optional[bool] = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    query = select(Detection).order_by(Detection.timestamp.desc())

    if agent_id:
        query = query.where(Detection.agent_id == agent_id)
    if detection_type:
        query = query.where(Detection.detection_type == detection_type)
    if min_severity:
        query = query.where(Detection.severity >= min_severity)
    if confirmed is not None:
        query = query.where(Detection.confirmed == confirmed)

    query = query.limit(limit)
    result = await db.execute(query)
    detections = result.scalars().all()

    return [DetectionResponse(
        id=d.id,
        detection_id=d.detection_id,
        agent_id=d.agent_id,
        detection_type=d.detection_type,
        severity=d.severity,
        evidence=d.evidence[:300] + "..." if len(d.evidence) > 300 else d.evidence,
        timestamp=d.timestamp.isoformat(),
        confirmed=d.confirmed
    ) for d in detections]

@router.get("/sybil-clusters")
async def list_sybil_clusters(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SybilCluster).order_by(SybilCluster.confidence.desc()))
    clusters = result.scalars().all()

    return [{
        "cluster_id": c.cluster_id,
        "members": c.member_agent_ids,
        "confidence": c.confidence,
        "shared_wallets": c.shared_wallets,
        "detected_at": c.detected_at.isoformat()
    } for c in clusters]
