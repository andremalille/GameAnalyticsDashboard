from app.models.gameevent import GameEventModel


async def mock_game_events(db):
    """
    Insert mocked game event for testing
    """
    db.add_all(
        [
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_101",
                session_id="session_1001",
                event_type="crop_harvested",
                payload={"crop": "potato", "quality": "gold", "amount": 5},
            ),
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_102",
                session_id="session_1002",
                event_type="crop_harvested",
                payload={"crop": "carrot", "quality": "silver", "amount": 5},
            ),
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_103",
                session_id="session_1003",
                event_type="crop_harvested",
                payload={"crop": "wheat", "quality": "normal", "amount": 10},
            ),
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_104",
                session_id="session_1004",
                event_type="crop_planted",
                payload={"crop": "apple", "fertilized": True},
            ),
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_105",
                session_id="session_1005",
                event_type="crop_planted",
                payload={"crop": "pear", "fertilized": False},
            ),
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_106",
                session_id="session_1006",
                event_type="crop_planted",
                payload={"crop": "potato", "fertilized": True},
            ),
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_107",
                session_id="session_1007",
                event_type="crop_sold",
                payload={"crop": "carrot", "amount": 15, "revenue": 3500},
            ),
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_108",
                session_id="session_1008",
                event_type="crop_sold",
                payload={"crop": "apple", "amount": 50, "revenue": 25000},
            ),
            GameEventModel(
                game_id="farmer_valley",
                player_id="player_109",
                session_id="session_1009",
                event_type="crop_sold",
                payload={"crop": "wheat", "amount": 100, "revenue": 50000},
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_201",
                session_id="session_2001",
                event_type="player_killed",
                payload={"weapon": "awp", "headshot": True},
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_202",
                session_id="session_2002",
                event_type="player_killed",
                payload={"weapon": "ak-47", "headshot": False},
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_203",
                session_id="session_2003",
                event_type="player_killed",
                payload={"weapon": "m4a1-s", "headshot": True},
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_204",
                session_id="session_2004",
                event_type="damage_dealt",
                payload={"weapon": "scar-l", "damage_amount": 27},
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_205",
                session_id="session_2005",
                event_type="damage_dealt",
                payload={"weapon": "ak-47", "damage_amount": 85},
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_206",
                session_id="session_2006",
                event_type="damage_dealt",
                payload={"weapon": "galil", "damage_amount": 100},
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_207",
                session_id="session_2007",
                event_type="item_used",
                payload={
                    "item": "flash",
                    "hit_enemy": True,
                    "hit_ally": False,
                },
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_208",
                session_id="session_2008",
                event_type="item_used",
                payload={
                    "item": "smoke",
                    "hit_enemy": False,
                    "hit_ally": False,
                },
            ),
            GameEventModel(
                game_id="shoot_and_strike",
                player_id="player_209",
                session_id="session_2009",
                event_type="item_used",
                payload={
                    "item": "grenade",
                    "hit_enemy": True,
                    "hit_ally": True,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_301",
                session_id="session_3001",
                event_type="pull_made",
                payload={
                    "banner": "limited",
                    "rarity": 3,
                    "featured": True,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_302",
                session_id="session_3002",
                event_type="pull_made",
                payload={
                    "banner": "debut",
                    "rarity": 2,
                    "featured": False,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_303",
                session_id="session_3003",
                event_type="pull_made",
                payload={
                    "banner": "rerun",
                    "rarity": 1,
                    "featured": False,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_304",
                session_id="session_3004",
                event_type="dungeon_cleared",
                payload={
                    "dungeon": "coins",
                    "success": True,
                    "activity_cost": 20,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_305",
                session_id="session_3005",
                event_type="dungeon_cleared",
                payload={
                    "dungeon": "weapons",
                    "success": False,
                    "activity_cost": 35,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_306",
                session_id="session_3006",
                event_type="dungeon_cleared",
                payload={
                    "dungeon": "dust",
                    "success": True,
                    "activity_cost": 50,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_307",
                session_id="session_3007",
                event_type="gems_received",
                payload={
                    "source": "daily",
                    "amount": 100,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_308",
                session_id="session_3008",
                event_type="gems_received",
                payload={
                    "source": "event",
                    "amount": 1200,
                },
            ),
            GameEventModel(
                game_id="gacha1999",
                player_id="player_309",
                session_id="session_3009",
                event_type="gems_received",
                payload={
                    "source": "purchase",
                    "amount": 1600,
                },
            ),
        ]
    )

    await db.commit()
