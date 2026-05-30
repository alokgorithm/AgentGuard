from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from app.config import settings
from app.database import init_db
from app.routers import agents, leaderboard, detections, incidents
from app.services.indexer import MantleIndexer
from app.services.detection_engine import DetectionEngine

indexer = MantleIndexer()
engine = DetectionEngine()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()

    # Start background tasks
    indexer_task = asyncio.create_task(indexer.run())
    engine_task = asyncio.create_task(engine.run())

    yield

    indexer.stop()
    engine.stop()
    indexer_task.cancel()
    engine_task.cancel()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="On-chain Trust & Safety Layer for Autonomous Agents on Mantle",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agents.router)
app.include_router(leaderboard.router)
app.include_router(detections.router)
app.include_router(incidents.router)

@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "status": "operational",
        "network": "Mantle",
        "track": "AI Alpha & Data -- The Turing Test Hackathon 2026"
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "indexer": indexer.running, "engine": engine.running}

@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back live stats
            await websocket.send_json({
                "type": "heartbeat",
                "timestamp": asyncio.get_event_loop().time(),
                "indexer_running": indexer.running,
                "engine_running": engine.running
            })
    except Exception:
        await websocket.close()
