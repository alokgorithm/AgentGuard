from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import Detection
from typing import List
from pydantic import BaseModel
from datetime import datetime, timedelta

router = APIRouter(prefix="/incidents", tags=["incidents"])

class IncidentFeedItem(BaseModel):
    id: int
    agent_id: int
    type: str
    severity: float
    title: str
    summary: str
    timestamp: str

@router.get("/feed", response_model=List[IncidentFeedItem])
async def get_incident_feed(
    hours: int = 24,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    since = datetime.utcnow() - timedelta(hours=hours)

    query = select(Detection).where(Detection.timestamp >= since).order_by(Detection.timestamp.desc()).limit(limit)
    result = await db.execute(query)
    detections = result.scalars().all()

    feed = []
    for d in detections:
        titles = {
            "wash": f"Wash Trading Detected on Agent #{d.agent_id}",
            "mev": f"MEV/Sandwich Attack by Agent #{d.agent_id}",
            "oracle": f"Oracle Manipulation by Agent #{d.agent_id}",
            "sybil": f"Sybil Cluster Linked to Agent #{d.agent_id}"
        }

        feed.append(IncidentFeedItem(
            id=d.id,
            agent_id=d.agent_id,
            type=d.detection_type,
            severity=d.severity,
            title=titles.get(d.detection_type, f"Anomaly Detected on Agent #{d.agent_id}"),
            summary=d.llm_report[:200] + "..." if d.llm_report and len(d.llm_report) > 200 else (d.llm_report or d.evidence[:200]),
            timestamp=d.timestamp.isoformat()
        ))

    return feed

@router.get("/stats")
async def get_incident_stats(db: AsyncSession = Depends(get_db)):
    since_24h = datetime.utcnow() - timedelta(hours=24)
    since_7d = datetime.utcnow() - timedelta(days=7)

    stats_24h = await db.execute(
        select(Detection.detection_type, func.count(Detection.id))
        .where(Detection.timestamp >= since_24h)
        .group_by(Detection.detection_type)
    )

    stats_7d = await db.execute(
        select(Detection.detection_type, func.count(Detection.id))
        .where(Detection.timestamp >= since_7d)
        .group_by(Detection.detection_type)
    )

    return {
        "last_24h": {k: v for k, v in stats_24h.all()},
        "last_7d": {k: v for k, v in stats_7d.all()}
    }
