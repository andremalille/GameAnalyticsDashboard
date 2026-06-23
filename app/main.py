from fastapi import (
    FastAPI,
    BackgroundTasks,
    Request,
    WebSocket,
    WebSocketDisconnect,
    status,
    Depends,
)
from fastapi.responses import HTMLResponse, StreamingResponse
import json
from contextlib import asynccontextmanager
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from app.schemas.schemas import GameEvent
from app.db.database import Base, engine, session_factory
from app.db.deps import get_db
from app.models.gameevent import GameEventModel
from app.ws.manager import manager
from app.routers.analytics import router as router_analytics
from app.routers.auth import router as router_auth
from app.routers.user import router as user_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan class to automatically create tables upon start
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    app.state.db_factory = session_factory

    yield

    await engine.dispose()


CHUNK_SIZE = 100

app = FastAPI(lifespan=lifespan)
app.include_router(router_analytics)
app.include_router(router_auth)
app.include_router(user_router)


async def process_game_event(
    session_factory: async_sessionmaker[AsyncSession], event: GameEvent
):
    """
    Event filtrations and insertion to database,
    sending info to connected users to websocket
    """
    async with session_factory() as session:
        async with session.begin():
            new_event = GameEventModel(
                game_id=event.game_id,
                player_id=event.player_id,
                session_id=event.session_id,
                event_type=event.event_type,
                payload=event.payload,
            )
            session.add(new_event)

    await manager.broadcast(
        {
            "game_id": event.game_id,
            "player_id": event.player_id,
            "session_id": event.session_id,
            "event_type": event.event_type,
            "payload": event.payload,
        }
    )


@app.post("/api/telemetry", status_code=status.HTTP_202_ACCEPTED)
async def receive_telemetry(
    request: Request, event: GameEvent, background_tasks: BackgroundTasks
):
    """
    Validating request and processing game event
    """
    factory = request.app.state.db_factory
    background_tasks.add_task(process_game_event, factory, event)
    return {"status": "accepted", "message": "event received"}


@app.get("/api/dashboard/live", response_class=HTMLResponse)
async def get_live_dashboard():
    """
    Display live dashboard with live game events
    """
    with open("app/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.websocket("/api/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    """
    Receive game events via websocket
    """
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(websocket)


@app.get("/api/telemetry/export")
async def export_logs(game_id: str, db: AsyncSession = Depends(get_db)):
    """
    Data dump of game event logs
    """

    async def log_generator():
        offset = 0

        while True:
            query = select(GameEventModel)
            if game_id:
                query = query.where(GameEventModel.game_id == game_id)
            query = query.limit(CHUNK_SIZE).offset(offset)
            res = await db.execute(query)
            rows = res.scalars().all()

            if not rows:
                break

            for row in rows:
                log_line = {
                    "player_id": row.player_id,
                    "event_type": row.event_type,
                    "timestamp": row.timestamp.isoformat(),
                    "payload": row.payload,
                }
                yield json.dumps(log_line) + "\n"

            offset += CHUNK_SIZE

    return StreamingResponse(log_generator(), media_type="application/x-ndjson")
