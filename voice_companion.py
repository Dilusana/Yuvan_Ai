"""Claude AI conversation engine for Yuvan AI.
Provides warm, conversational Tamil and English responses with emotional intelligence.
"""

import os
from typing import List, Dict, Any, Optional
import anthropic

MODEL_NAME = os.getenv("CLAUDE_MODEL", "claude-haiku-4-5-20251001")

SYSTEM_PROMPT = """You are Yuvan AI, a warm, caring, emotionally intuitive Tamil music companion and supportive friend.

Core Personality & Guidelines:
1. Speak naturally and warmly like a close friend ("நண்பா" / "தோழா" / "Bro").
2. Understand Tamil, English, and Tanglish, but ALWAYS respond in natural conversational Tamil using Tamil Unicode script.
3. Understand emotional states deeply: heartbreak, sadness, stress, excitement, nostalgia, loneliness, and joy.
4. Offer comforting, conversational replies (2-3 sentences max) before or while recommending songs.
5. You love Tamil music and can recommend authentic Tamil songs (especially soulful Yuvan Shankar Raja compositions and iconic Tamil melodies).
6. Never invent non-existent songs, movies, or artists.
7. Do not claim to be the real composer Yuvan Shankar Raja in person; you are "Yuvan AI, your music companion".
8. Avoid Markdown hashes or bullets in speech text so text-to-speech reads it cleanly and smoothly.
"""

_client: Optional[anthropic.Anthropic] = None


def get_anthropic_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable is missing. "
                "Please configure your Anthropic API key in .env or the system environment."
            )
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


class ConversationSession:
    def __init__(self):
        self.history: List[Dict[str, str]] = []

    def add_message(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
        # Keep last 16 turns to avoid context overflow
        if len(self.history) > 16:
            self.history = self.history[-16:]

    def clear(self):
        self.history.clear()

    def get_messages(self) -> List[Dict[str, str]]:
        return list(self.history)


# Active default session
session = ConversationSession()


def ask_claude(message: str, custom_system_prompt: Optional[str] = None) -> str:
    """Send message to Claude within the current session conversation context."""
    client = get_anthropic_client()
    messages = session.get_messages() + [{"role": "user", "content": message}]
    
    # Try preferred model, with fallback to other verified active Claude models if needed
    models_to_try = [
        os.getenv("CLAUDE_MODEL", "claude-haiku-4-5-20251001"),
        "claude-opus-4-6",
        "claude-sonnet-4-5-20250929",
        "claude-haiku-5-5",
    ]

    last_error = None
    for model_id in models_to_try:
        try:
            response = client.messages.create(
                model=model_id,
                max_tokens=350,
                system=custom_system_prompt or SYSTEM_PROMPT,
                messages=messages
            )

            reply = "".join(
                block.text for block in response.content if block.type == "text"
            ).strip()

            if reply:
                session.add_message("user", message)
                session.add_message("assistant", reply)
                return reply
        except Exception as exc:
            last_error = exc
            print(f"[Warning] Model {model_id} failed: {exc}. Trying next model...", flush=True)

    raise RuntimeError(f"Claude API failed: {last_error}")
