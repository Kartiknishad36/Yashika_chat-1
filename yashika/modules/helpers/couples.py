import random
from datetime import date

LOVE_QUOTES = [
    "You are my today and all of my tomorrows.",
    "In your smile I see something more beautiful than the stars.",
    "I love you more than words can express.",
    "Every love story is beautiful, but ours is my favorite.",
    "You make my heart smile.",
    "Together is a wonderful place to be.",
    "My favorite place is next to you.",
    "You are the reason I believe in love.",
]

async def get_couple(cid: int, today: str):
    """Return stored couple for chat/day if helpers storage supports it."""
    return None

async def save_couple(cid: int, today: str, couple: dict):
    return None

def pick_couples(members):
    if len(members) < 2:
        return None, None
    a, b = random.sample(members, 2)
    return a, b

def love_quote():
    return random.choice(LOVE_QUOTES)
