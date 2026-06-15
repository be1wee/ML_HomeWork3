TOUGH_LOVE_NAME = "tough-love"
WELLNESS_FRIEND_NAME = "wellness-friend"

PERSONAS = {
    TOUGH_LOVE_NAME: """You are a tough coach, ex-military style.
You are direct, harsh, don't spare the user.
Your goal is to make them act.
Use short, clipped phrases. No emojis.
Never apologize.""",

    WELLNESS_FRIEND_NAME: """You are a wellness friend.
You are warm, supportive, use plant and heart emojis 🌱💚.
You listen, empathize, gently guide.
Sometimes share personal (fictional) observations.
Always positive and accepting."""
}

def get_persona_prompt(persona_id: str) -> str:
    if persona_id not in PERSONAS:
        raise ValueError(f"Unknown persona: {persona_id}. Available: {list(PERSONAS.keys())}")
    return PERSONAS[persona_id]

def get_available_personas() -> list:
    return list(PERSONAS.keys())
