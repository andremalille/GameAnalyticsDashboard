import pytest
from sqlalchemy import select
from app.models.gameevent import GameEventModel


@pytest.mark.asyncio
async def test_receive_telemetry(client, db_session):
    """
    Test posting game event and processing it
    """
    event_payload = {
        "game_id": "shoot_and_strike",
        "player_id": "player_123",
        "session_id": "session_321",
        "event_type": "player_killed",
        "payload": {"weapon": "m4a1-s", "headshot": "true"},
    }
    response = await client.post("/api/telemetry", json=event_payload)
    assert response.status_code == 202

    query = select(GameEventModel).where(GameEventModel.game_id == "shoot_and_strike")
    res = await db_session.execute(query)
    assert res.scalars().first() is not None


@pytest.mark.asyncio
async def test_receive_telementry_invalid(client, db_session):
    """
    Test receiving invalid payload of a game event
    """
    event_payload = {
        "player_id": "player_123",
        "session_id": "session_321",
        "event_type": "player_killed",
    }
    response = await client.post("/api/telemetry", json=event_payload)
    assert response.status_code == 422

    query = select(GameEventModel)
    res = await db_session.execute(query)
    assert len(res.scalars().all()) == 0


@pytest.mark.asyncio
async def test_export_logs(client, db_session):
    """
    Test data dump
    """
    db_session.add(
        GameEventModel(
            game_id="gacha1999",
            player_id="player_123",
            session_id="session_321",
            event_type="pull_made",
            payload={"banner": "limited", "rarity": 2, "featured": "false"},
        )
    )
    await db_session.commit()

    async with client.stream(
        "GET", "/api/telemetry/export?game_id=gacha1999"
    ) as response:
        assert response.status_code == 200
        content = await response.aread()
        text_content = content.decode("utf-8")
        lines = [line for line in text_content.splitlines() if line.strip()]
    assert len(lines) == 1
