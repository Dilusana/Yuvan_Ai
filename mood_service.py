"""Mood detection and song recommendation service for Yuvan AI.
Supports 8 core emotional states in Tamil, English, and Tanglish.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional

DATA_FILE = Path(__file__).resolve().parent / "data" / "songs.json"

MOODS = [
    "Happy",
    "Sad",
    "Heartbreak",
    "Romantic",
    "Relaxed",
    "Motivated",
    "Stressed",
    "Nostalgic"
]

# Keywords mapped to moods across Tamil stems, Tanglish, and English
MOOD_KEYWORDS = {
    "Heartbreak": [
        "breakup", "heartbreak", "heartbroken", "dumped", "cheated", "pirivu", "pirinthu", "pirinju",
        "காதல் தோல்வி", "பிரிவு", "பிரிஞ்சு", "பிரிந்து", "வலிக்கிறது", "விட்டு போயி", "துரோகம்"
    ],
    "Sad": [
        "sad", "crying", "depressed", "lonely", "unhappy", "hurting", "pain", "miss her",
        "miss him", "miss you", "azhugai", "kavalai", "sogam", "vali", "thanimai",
        "சோக", "கவலை", "அழு", "தனிமை", "கஷ்டமா", "கஷ்டம்", "மனசு சரியில்லை", "வலிக்கிது", "ஏக்கம்"
    ],
    "Stressed": [
        "stressed", "anxious", "pressure", "overwhelmed", "headache", "tired", "exhausted",
        "tension", "bore", "burnout", "paraparapu", "aluppu",
        "டென்ஷன்", "பயம்", "தலைவலி", "களைப்பு", "அழுத்தம்", "மன அழுத்தம்"
    ],
    "Romantic": [
        "romantic", "love", "crush", "lover", "kadhal", "anbu", "propose", "romance",
        "காதல்", "அன்பு", "ஆசை", "பிரியம்", "காதலி", "காதலன்", "மனசுக்கு பிடிச்ச"
    ],
    "Relaxed": [
        "relaxed", "chill", "peaceful", "calm", "sleep", "soothing", "meditation",
        "amaithi", "nimmathi", "leisure",
        "அமைதி", "நிம்மதி", "தூக்கம்", "இளைப்பாறுதல்", "சாந்தம்"
    ],
    "Motivated": [
        "motivated", "gym", "workout", "energy", "power", "study", "exam", "focus", "win",
        "confidence", "inspiration", "vetri", "thunivu", "nambikkai",
        "வெற்றி", "துணிவு", "முயற்சி", "உற்சாகம்", "நம்பிக்கை", "வெல்வோம்"
    ],
    "Happy": [
        "happy", "joy", "celebrate", "party", "excited", "fun", "laughter", "awesome",
        "sandhosham", "kondattam", "magizchi", "kushi", "jolly",
        "மகிழ்ச்சி", "மகிழ்", "சந்தோஷ", "கொண்டாட்டம்", "குஷி", "ஜாலி"
    ],
    "Nostalgic": [
        "nostalgic", "childhood", "school", "college", "old memories", "memories", "past",
        "vintage", "marakkala", "ninaivugal",
        "நினைவு", "பழைய", "பள்ளி", "நாட்கள்", "ஞாபகம்"
    ]
}


def load_songs() -> List[Dict[str, Any]]:
    if not DATA_FILE.is_file():
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


ALL_SONGS = load_songs()


def detect_mood_from_text(text: str, default: str = "Relaxed") -> str:
    """Analyze input text in Tamil or English to detect the dominant emotional mood."""
    cleaned = text.lower().strip()
    
    # Priority check: Heartbreak before general Sad
    for mood, keywords in MOOD_KEYWORDS.items():
        for kw in keywords:
            if kw in cleaned:
                return mood
                
    return default


def get_recommendations_for_mood(mood: str, limit: int = 3) -> List[Dict[str, Any]]:
    """Retrieve 1 to 3 relevant songs for the selected mood from the structured catalog."""
    matching = [s for s in ALL_SONGS if mood in s.get("mood_tags", [])]
    
    # If fewer than required, fall back to relaxed/popular
    if not matching:
        matching = ALL_SONGS[:limit]
        
    # Put songs with authorized playback first if available
    matching.sort(key=lambda s: 0 if s.get("playback_source") else 1)
    return matching[:limit]


def get_song_by_id(song_id: str) -> Optional[Dict[str, Any]]:
    for s in ALL_SONGS:
        if s["id"] == song_id:
            return s
    return None
