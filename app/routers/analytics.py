from fastapi import APIRouter, Depends, status
from typing import Optional
from sqlalchemy import select, func, cast, text, asc, desc, case, Integer, Numeric
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.deps import get_db
from app.models.gameevent import GameEventModel
from app.schemas.schemas import GameEvent
from app.models.user import User
from app.core.security import get_current_user

router = APIRouter()


@router.get(
    "/api/telemetry/all",
    response_model=list[GameEvent],
    status_code=status.HTTP_200_OK,
)
async def get_all_dashboard(
    game_id: Optional[str] = None,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Receive all game events in database for all games or one specific
    """
    query = select(GameEventModel)
    if game_id:
        query = query.where(GameEventModel.game_id == game_id)
    res = await db.scalars(query)
    return res.all()


@router.get("/api/telemetry/overview", status_code=status.HTTP_200_OK)
async def get_game_overview(
    game_id: Optional[str] = None,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    General overview for all games or a specific one
    """
    query = select(
        GameEventModel.game_id.label("game"),
        func.count(GameEventModel.id).label("total_events"),
        func.count(GameEventModel.player_id.distinct()).label("unique_players"),
    )
    if game_id:
        query = query.where(GameEventModel.game_id == game_id)
    query = query.group_by(GameEventModel.game_id)
    res = await db.execute(query)
    if game_id:
        return res.mappings().first()
    else:
        return res.mappings().all()


@router.get(
    "/api/telemetry/analytics/farmer-valley/crops-profit",
    status_code=status.HTTP_200_OK,
)
async def crops_profit(
    _: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Calculate profit for all crops for selling in Farmer Valley
    """
    query = (
        select(
            GameEventModel.payload["crop"].astext.label("crop_name"),
            func.sum(cast(GameEventModel.payload["amount"].astext, Integer)).label(
                "total_amount"
            ),
            func.sum(cast(GameEventModel.payload["revenue"].astext, Integer)).label(
                "total_revenue"
            ),
        )
        .where(
            GameEventModel.game_id == "farmer_valley",
            GameEventModel.event_type == "crop_sold",
        )
        .group_by(text("crop_name"))
        .order_by(desc("total_revenue"))
    )

    res = await db.execute(query)
    return res.mappings().all()


@router.get(
    "/api/telemetry/analytics/farmer-valley/crops-popularity",
    status_code=status.HTTP_200_OK,
)
async def crops_popularity(
    _: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Calculate popularity for each crop to be planted in Farmer Valley
    """
    query = (
        select(
            GameEventModel.payload["crop"].astext.label("crop_name"),
            func.count(GameEventModel.id).label("total_planted"),
        )
        .where(
            GameEventModel.game_id == "farmer_valley",
            GameEventModel.event_type == "crop_planted",
        )
        .group_by(text("crop_name"))
        .order_by(desc("total_planted"))
    )

    res = await db.execute(query)
    return res.mappings().all()


@router.get(
    "/api/telemetry/analytics/farmer-valley/crops_qualities",
    status_code=status.HTTP_200_OK,
)
async def crops_rarities(
    _: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Percantage of each crop quality after being harvested
    """
    amount_expression = cast(GameEventModel.payload["amount"].astext, Integer)
    quality_expression = GameEventModel.payload["quality"].astext

    query = select(
        func.sum(amount_expression).label("total_harvested"),
        func.sum(amount_expression)
        .filter(quality_expression == "normal")
        .label("normal_crops"),
        func.sum(amount_expression)
        .filter(quality_expression == "silver")
        .label("silver_crops"),
        func.sum(amount_expression)
        .filter(quality_expression == "gold")
        .label("gold_crops"),
    ).where(
        GameEventModel.game_id == "farmer_valley",
        GameEventModel.event_type == "crop_harvested",
    )

    execute = await db.execute(query)
    execute = execute.mappings().one()
    total_harvested = execute["total_harvested"] or 0
    res = {
        "normal": ((execute["normal_crops"] or 0) / total_harvested) * 100,
        "silver": ((execute["silver_crops"] or 0) / total_harvested) * 100,
        "gold": ((execute["gold_crops"] or 0) / total_harvested) * 100,
    }

    return res


@router.get(
    "/api/telemetry/analytics/shoot-and-strike/best-weapons",
    status_code=status.HTTP_200_OK,
)
async def best_weapons(
    _: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Weapons with most kills and their headshot percentage in Shoot and Strike
    """
    headshot_count = func.sum(
        case((GameEventModel.payload["headshot"].astext == "true", 1), else_=0)
    )
    total_kills = func.count(GameEventModel.id)

    query = (
        select(
            GameEventModel.payload["weapon"].astext.label("weapon_name"),
            total_kills.label("total_kills"),
            cast((headshot_count * 100 / total_kills), Numeric(5, 2)).label(
                "headshot_percentage"
            ),
        )
        .where(
            GameEventModel.game_id == "shoot_and_strike",
            GameEventModel.event_type == "player_killed",
        )
        .group_by(text("weapon_name"))
        .order_by(desc("total_kills"))
    )

    res = await db.execute(query)
    return res.mappings().all()


@router.get(
    "/api/telemetry/analytics/shoot-and-strike/most_damage",
    status_code=status.HTTP_200_OK,
)
async def most_damage(
    _: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Top players with the most damage dealt in Shoot and Strike
    """
    query = (
        select(
            GameEventModel.player_id.label("player"),
            func.sum(
                cast(GameEventModel.payload["damage_amount"].astext, Integer)
            ).label("damage"),
        )
        .where(
            GameEventModel.game_id == "shoot_and_strike",
            GameEventModel.event_type == "damage_dealt",
        )
        .group_by(text("player"))
        .order_by(desc("damage"))
    )

    res = await db.execute(query)
    return res.mappings().all()


@router.get(
    "/api/telemetry/analytics/shoot-and-strike/best-items",
    status_code=status.HTTP_200_OK,
)
async def best_items(
    _: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Items with the most usage rate in Shoot and Strike
    """
    hit_enemy = func.sum(
        case((GameEventModel.payload["hit_enemy"].astext == "true", 1), else_=0)
    )
    hit_ally = func.sum(
        case((GameEventModel.payload["hit_ally"].astext == "true", 1), else_=0)
    )
    total_usages = func.count(GameEventModel.id)

    query = (
        select(
            GameEventModel.payload["item"].astext.label("item_name"),
            total_usages.label("total_usages"),
            cast((hit_enemy * 100 / total_usages), Numeric(5, 2)).label(
                "hit_enemy_percentage"
            ),
            cast((hit_ally * 100 / total_usages), Numeric(5, 2)).label(
                "hit_ally_percentage"
            ),
        )
        .where(
            GameEventModel.game_id == "shoot_and_strike",
            GameEventModel.event_type == "item_used",
        )
        .group_by(text("item_name"))
        .order_by(desc("hit_enemy_percentage"))
        .order_by(asc("hit_ally_percentage"))
    )

    res = await db.execute(query)
    return res.mappings().all()


@router.get(
    "/api/telemetry/analytics/gacha1999/pulls-made", status_code=status.HTTP_200_OK
)
async def pulls_made(
    _: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Pulls made on each banner, amount of legendary characters received and win rate in Gacha1999
    """
    legendary_pulls = func.sum(
        case((GameEventModel.payload["rarity"].astext == "3", 1), else_=0)
    )
    win = func.sum(
        case((GameEventModel.payload["featured"].astext == "true", 1), else_=0)
    )
    total_pulls = func.count(GameEventModel.id)

    query = (
        select(
            GameEventModel.payload["banner"].astext.label("banner_type"),
            total_pulls.label("pulls_made"),
            cast((win * 100 / total_pulls), Numeric(5, 2)).label("featured_win_rate"),
            legendary_pulls.label("legendary_pulls"),
        )
        .where(
            GameEventModel.game_id == "gacha1999",
            GameEventModel.event_type == "pull_made",
        )
        .group_by(text("banner_type"))
        .order_by(desc("pulls_made"))
    )

    res = await db.execute(query)
    return res.mappings().all()


@router.get(
    "/api/telemetry/analytics/gacha1999/dungeons", status_code=status.HTTP_200_OK
)
async def dungeons(
    _: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Dungeons clearance rates in Gacha1999
    """
    success = func.sum(
        case((GameEventModel.payload["success"].astext == "true", 1), else_=0)
    )
    times_cleared = func.count(GameEventModel.id)

    query = (
        select(
            GameEventModel.payload["dungeon"].astext.label("dungeon_type"),
            times_cleared.label("times_cleared"),
            cast((success * 100 / times_cleared), Numeric(5, 2)).label("success_rate"),
            func.sum(
                cast(GameEventModel.payload["activity_cost"].astext, Integer)
            ).label("total_activity_cost"),
        )
        .where(
            GameEventModel.game_id == "gacha1999",
            GameEventModel.event_type == "dungeon_cleared",
        )
        .group_by(text("dungeon_type"))
        .order_by(asc("success_rate"))
    )

    res = await db.execute(query)
    return res.mappings().all()


@router.get("/api/telemetry/analytics/gacha1999/gems", status_code=status.HTTP_200_OK)
async def gems(_: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """
    Gems received by players in Gacha1999
    """
    source_sums_subquery = (
        select(
            GameEventModel.player_id.label("player"),
            func.sum(cast(GameEventModel.payload["amount"].astext, Integer)).label(
                "total_amount"
            ),
            GameEventModel.payload["source"].astext.label("gem_source"),
        )
        .where(
            GameEventModel.game_id == "gacha1999",
            GameEventModel.event_type == "gems_received",
        )
        .group_by(text("player"), text("gem_source"))
        .subquery()
    )

    ranked_sources_subquery = select(
        source_sums_subquery.c.player,
        source_sums_subquery.c.gem_source,
        source_sums_subquery.c.total_amount,
        func.row_number()
        .over(
            partition_by=source_sums_subquery.c.player,
            order_by=desc(source_sums_subquery.c.total_amount),
        )
        .label("rank"),
        func.sum(source_sums_subquery.c.total_amount)
        .over(partition_by=source_sums_subquery.c.player)
        .label("general_total_amount"),
    ).subquery()

    query = (
        select(
            ranked_sources_subquery.c.player,
            ranked_sources_subquery.c.general_total_amount,
            ranked_sources_subquery.c.gem_source.label("top_source"),
            ranked_sources_subquery.c.total_amount.label("top_source_amount"),
        )
        .where(ranked_sources_subquery.c.rank == 1)
        .order_by(desc(ranked_sources_subquery.c.general_total_amount))
    )

    res = await db.execute(query)
    return res.mappings().all()
