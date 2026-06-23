import pytest
from sqlalchemy import select
from test.mock_events import mock_game_events


@pytest.mark.asyncio
async def test_get_all_dashboard(client, db_session):
    """
    Test receiving all game events
    """
    await mock_game_events(db_session)

    response = await client.get("/api/telemetry/all")
    assert response.status_code == 200
    assert len(response.json()) == 27
    response = await client.get("/api/telemetry/all?game_id=farmer_valley")
    assert response.status_code == 200
    assert len(response.json()) == 9


@pytest.mark.asyncio
async def test_get_game_overview(client, db_session):
    """
    Test getting general game overview
    """
    await mock_game_events(db_session)

    response = await client.get("/api/telemetry/overview")
    assert response.status_code == 200
    assert len(response.json()) == 3
    response = await client.get("/api/telemetry/overview?game_id=farmer_valley")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert data["total_events"] == 9
    assert data["unique_players"] == 9


@pytest.mark.asyncio
async def test_crops_profit(client, db_session):
    """
    Test calculating profit of crops
    """
    await mock_game_events(db_session)

    response = await client.get("/api/telemetry/analytics/farmer-valley/crops-profit")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["crop_name"] == "wheat"
    assert data[0]["total_amount"] == 100
    assert data[0]["total_revenue"] == 50000


@pytest.mark.asyncio
async def test_crops_popularity(client, db_session):
    """
    Test calculating popularity of crops
    """
    await mock_game_events(db_session)

    response = await client.get(
        "/api/telemetry/analytics/farmer-valley/crops-popularity"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["crop_name"] == "apple"


@pytest.mark.asyncio
async def test_crop_rarities(client, db_session):
    """
    Test getting crop rarities analytics
    """
    await mock_game_events(db_session)

    response = await client.get(
        "/api/telemetry/analytics/farmer-valley/crops_qualities"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data["normal"] == 50.0
    assert data["silver"] == 25.0
    assert data["gold"] == 25.0


@pytest.mark.asyncio
async def test_best_weapons(client, db_session):
    """
    Test analyzing best weapons
    """
    await mock_game_events(db_session)

    response = await client.get(
        "/api/telemetry/analytics/shoot-and-strike/best-weapons"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["weapon_name"] == "ak-47"
    assert data[0]["total_kills"] == 1
    assert data[0]["headshot_percentage"] == 0.0


@pytest.mark.asyncio
async def test_most_damage(client, db_session):
    """
    Test getting the top of players by their damage dealt
    """
    await mock_game_events(db_session)

    response = await client.get("/api/telemetry/analytics/shoot-and-strike/most_damage")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["player"] == "player_206"
    assert data[0]["damage"] == 100


@pytest.mark.asyncio
async def test_best_items(client, db_session):
    """
    Test analyzing best items
    """
    await mock_game_events(db_session)

    response = await client.get("/api/telemetry/analytics/shoot-and-strike/best-items")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["item_name"] == "flash"
    assert data[0]["hit_enemy_percentage"] == 100.0
    assert data[0]["hit_ally_percentage"] == 0.0


@pytest.mark.asyncio
async def test_pulls_made(client, db_session):
    """
    Test banner analysis and player pulls
    """
    await mock_game_events(db_session)

    response = await client.get("/api/telemetry/analytics/gacha1999/pulls-made")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["banner_type"] == "debut"
    assert data[0]["pulls_made"] == 1
    assert data[0]["featured_win_rate"] == 0.0
    assert data[0]["legendary_pulls"] == 0


@pytest.mark.asyncio
async def test_dungeons(client, db_session):
    """
    Test dungeon clearance analysis
    """
    await mock_game_events(db_session)

    response = await client.get("/api/telemetry/analytics/gacha1999/dungeons")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["dungeon_type"] == "weapons"
    assert data[0]["times_cleared"] == 1
    assert data[0]["success_rate"] == 0.0
    assert data[0]["total_activity_cost"] == 35


@pytest.mark.asyncio
async def test_gems(client, db_session):
    """
    Test gem acqusition analysis
    """
    await mock_game_events(db_session)

    response = await client.get("/api/telemetry/analytics/gacha1999/gems")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["player"] == "player_309"
    assert data[0]["general_total_amount"] == 1600
    assert data[0]["top_source"] == "purchase"
    assert data[0]["top_source_amount"] == 1600
