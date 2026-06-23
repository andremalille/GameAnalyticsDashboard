import asyncio
import random
import httpx

API_URL = "http://127.0.0.1:8000/api/telemetry"
NUMBER_OF_EVENTS = 100

EVENT_TYPES_FARMER_VALLEY = ["crop_harvested", "crop_planted", "crop_sold"]
FARMER_VALLEY_CROPS = ["potato", "carrot", "wheat", "apple", "pear"]
FARMER_VALLEY_QUALITIES = ["normal", "silver", "gold"]

EVENT_TYPES_SHOOT_AND_STRIKE = ["player_killed", "damage_dealt", "item_used"]
SHOOT_AND_STRIKE_WEAPONS = ["awp", "ak-47", "scar-l", "galil", "m4a1-s"]
SHOOT_AND_STRIKE_ITEMS = ["smoke", "flash", "grenade", "molotov"]

EVENT_TYPES_GACHA1999 = ["pull_made", "dungeon_cleared", "gems_received"]
GACHA1999_BANNERS = ["standart", "rerun", "debut", "special", "limited"]
GACHA1999_DUNGEONS = ["coins", "dust", "ascention", "weapons"]
GACHA1999_SOURCES = ["event", "daily", "purchase"]


def generate_payload(event_type: str) -> dict:
    """
    Generate payload field for game events
    """
    if event_type == "crop_harvested":
        return {
            "crop": random.choice(FARMER_VALLEY_CROPS),
            "quality": random.choice(FARMER_VALLEY_QUALITIES),
            "amount": random.randint(1, 5),
        }
    elif event_type == "crop_planted":
        return {
            "crop": random.choice(FARMER_VALLEY_CROPS),
            "fertilized": random.choice([True, False]),
        }
    elif event_type == "crop_sold":
        return {
            "crop": random.choice(FARMER_VALLEY_CROPS),
            "amount": random.randint(1, 100),
            "revenue": random.randint(100, 100000),
        }
    elif event_type == "player_killed":
        return {
            "weapon": random.choice(SHOOT_AND_STRIKE_WEAPONS),
            "headshot": random.choice([True, False]),
        }
    elif event_type == "damage_dealt":
        return {
            "weapon": random.choice(SHOOT_AND_STRIKE_WEAPONS),
            "damage_amount": random.randint(1, 100),
        }
    elif event_type == "item_used":
        return {
            "item": random.choice(SHOOT_AND_STRIKE_ITEMS),
            "hit_enemy": random.choice([True, False]),
            "hit_ally": random.choice([True, False]),
        }
    elif event_type == "pull_made":
        return {
            "banner": random.choice(GACHA1999_BANNERS),
            "rarity": random.choice([1, 2, 3]),
            "featured": random.choice([True, False]),
        }
    elif event_type == "dungeon_cleared":
        return {
            "dungeon": random.choice(GACHA1999_DUNGEONS),
            "success": random.choice([True, False]),
            "activity_cost": random.randint(0, 50),
        }
    else:
        return {
            "source": random.choice(GACHA1999_SOURCES),
            "amount": random.randint(10, 1600),
        }


async def send_mock_events():
    """
    Send random events from mocked games to client
    """
    async with httpx.AsyncClient() as client:
        counter = 0
        while counter < NUMBER_OF_EVENTS:
            game = random.choice(["farmer_valley", "shoot_and_strike", "gacha1999"])

            if game == "farmer_valley":
                event_type = random.choice(EVENT_TYPES_FARMER_VALLEY)
                event_data = {
                    "game_id": game,
                    "player_id": f"player_{random.randint(1, 3000)}",
                    "session_id": f"session_id_{random.randint(1, 10000)}",
                    "event_type": event_type,
                    "payload": generate_payload(event_type),
                }
            elif game == "shoot_and_strike":
                event_type = random.choice(EVENT_TYPES_SHOOT_AND_STRIKE)
                event_data = {
                    "game_id": game,
                    "player_id": f"player_{random.randint(1, 3000)}",
                    "session_id": f"session_id_{random.randint(10001, 20000)}",
                    "event_type": event_type,
                    "payload": generate_payload(event_type),
                }
            else:
                event_type = random.choice(EVENT_TYPES_GACHA1999)
                event_data = {
                    "game_id": game,
                    "player_id": f"player_{random.randint(1, 3000)}",
                    "session_id": f"session_id_{random.randint(20001, 30000)}",
                    "event_type": event_type,
                    "payload": generate_payload(event_type),
                }

            try:
                response = await client.post(API_URL, json=event_data)
                print(
                    f"Event sent for game {game}. Server response: {response.status_code}"
                )
            except Exception as e:
                print(f"Connection error: {e}")

            await asyncio.sleep(0.5)
            counter += 1


if __name__ == "__main__":
    asyncio.run(send_mock_events())
