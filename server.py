"""FastAPI main server for Yuvan AI — Tamil Voice-Based Music Companion.
Serves both REST APIs and the React desktop interface.
"""

import os
import io
import asyncio
import base64
from pathlib import Path
from typing import Optional, List, Dict, Any
from threading import Lock

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Safe load local .env if present
env_file = Path(__file__).resolve().parent / ".env"
if env_file.is_file():
    with open(env_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

from audio_transcriber import transcribe_tamil_audio, get_whisper_model
from voice_engine import generate_voice, stop_indicf5_worker, VOICE_PROVIDER, EDGE_VOICE
from voice_companion import SYSTEM_PROMPT, ask_claude, session
from mood_service import (
    MOODS,
    detect_mood_from_text,
    get_recommendations_for_mood,
    ALL_SONGS,
    get_song_by_id,
)

BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "singing_engine" / "audio"
DIST_DIR = BASE_DIR / "dist"

app = FastAPI(
    title="Yuvan AI — Tamil Voice-Based Music Companion",
    description="Conversational Tamil Music AI powered by Claude, Faster-Whisper, and Edge TTS.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_lock = Lock()


def songs_with_available_audio(songs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    available_songs = []
    for song in songs:
        song_data = dict(song)
        playback_source = song_data.get("playback_source")
        if playback_source and not (AUDIO_DIR / Path(playback_source).name).is_file():
            song_data["playback_source"] = None
        available_songs.append(song_data)
    return available_songs


class ChatRequest(BaseModel):
    message: str
    mood: Optional[str] = None
    voice_enabled: bool = True


@app.on_event("startup")
async def startup_event():
    print("=" * 60)
    print(" Yuvan AI v1.0 Backend Initialized")
    print(f" Working Directory: {BASE_DIR}")
    print(f" Voice Provider:    {os.getenv('VOICE_PROVIDER', VOICE_PROVIDER)}")
    print(f" Edge Voice:        {EDGE_VOICE}")
    has_key = bool(os.getenv("ANTHROPIC_API_KEY"))
    print(f" Anthropic API Key: {'Configured' if has_key else 'MISSING'}")
    print("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    await stop_indicf5_worker()


@app.get("/api/health")
def health():
    return {
        "status": "online",
        "app": "Yuvan AI",
        "version": "1.0.0",
        "anthropic_configured": bool(os.getenv("ANTHROPIC_API_KEY")),
        "voice_provider": os.getenv("VOICE_PROVIDER", VOICE_PROVIDER),
        "total_songs": len(ALL_SONGS),
        "supported_moods": MOODS,
    }


@app.get("/api/songs")
def list_songs(mood: Optional[str] = Query(None)):
    """Retrieve full song catalog or filter by mood."""
    if mood:
        return songs_with_available_audio(get_recommendations_for_mood(mood, limit=10))
    return songs_with_available_audio(ALL_SONGS)


@app.get("/api/songs/{song_id}")
def get_song(song_id: str):
    song = get_song_by_id(song_id)
    if not song:
        raise HTTPException(404, f"Song '{song_id}' not found")
    return songs_with_available_audio([song])[0]


@app.get("/audio/{filename}")
def stream_audio(filename: str):
    """Serve authorized local audio tracks safely."""
    # Prevent directory traversal
    clean_filename = Path(filename).name
    file_path = AUDIO_DIR / clean_filename

    if not file_path.is_file():
        raise HTTPException(404, f"Audio track '{clean_filename}' is not stored locally.")

    media_type = "audio/mpeg" if file_path.suffix == ".mp3" else "audio/wav"
    return FileResponse(file_path, media_type=media_type)


@app.post("/api/session/reset")
def reset_session():
    """Clear conversation history for a new conversation session."""
    session.clear()
    return {"ok": True, "message": "Conversation history cleared."}


@app.get("/api/singing/status")
def singing_status():
    """Information on experimental AI singing engine status."""
    return {
        "status": "Coming Soon",
        "ready": False,
        "features": {
            "vocal_separation": "HTDemucs available",
            "melody_extraction": "Midi aligner present",
            "voice_synthesis": "RVC singing weights missing for Yuvan's voice model",
        },
        "message": (
            "Experimental AI Singing is under active R&D. "
            "A trained Yuvan singing voice model (.pth) is required before vocal conversion can run."
        ),
    }


def execute_claude_turn(
    message: str,
    current_mood: str,
    recommendations: List[Dict[str, Any]],
) -> str:
    """Synchronous Claude turn with thread safety and contextual system guidance."""
    contextual_prompt = (
        f"[User's detected or chosen music mood: {current_mood}]\n"
        f"{message}"
    )
    song_list = "\n".join(
        f"- {song['title']} — {song['artist']} ({song['movie']})"
        for song in recommendations
    )
    recommendation_guidance = (
        f"\n\nFor this turn, recommend at most one song, and only from this curated "
        f"list for the user's mood. Do not invent or substitute song titles. "
        f"If none fit the user's request, do not name a song.\n{song_list or '(No matching songs available.)'}"
    )
    with api_lock:
        return ask_claude(
            contextual_prompt,
            custom_system_prompt=f"{SYSTEM_PROMPT}{recommendation_guidance}",
        )


@app.post("/api/chat")
async def chat(payload: ChatRequest):
    """Handle text message, detect mood, query Claude, and generate voice audio."""
    clean_msg = payload.message.strip()
    if not clean_msg:
        raise HTTPException(400, "Message cannot be empty")

    # Detect mood if not explicitly supplied
    detected_mood = payload.mood if payload.mood in MOODS else detect_mood_from_text(clean_msg)
    recommendations = songs_with_available_audio(
        get_recommendations_for_mood(detected_mood, limit=3)
    )

    try:
        reply = await asyncio.to_thread(
            execute_claude_turn, clean_msg, detected_mood, recommendations
        )
    except Exception as exc:
        raise HTTPException(500, f"Claude interaction error: {exc}") from exc

    audio_b64 = None
    if payload.voice_enabled and reply:
        try:
            audio_b64 = await generate_voice(reply)
        except Exception as exc:
            print(f"[Warning] Voice generation error: {exc}", flush=True)

    return {
        "reply": reply,
        "mood": detected_mood,
        "recommendations": recommendations,
        "audio_base64": audio_b64,
    }


@app.post("/api/voice")
async def voice(
    audio: UploadFile = File(...),
    mood: Optional[str] = Form(None),
    voice_enabled: bool = Form(True),
):
    """Handle audio voice upload, transcribe with Faster-Whisper, and return AI spoken response."""
    audio_bytes = await audio.read()
    if len(audio_bytes) == 0:
        raise HTTPException(400, "Empty audio recording received")
    if len(audio_bytes) > 25_000_000:
        raise HTTPException(413, "Audio recording exceeds maximum permitted size (25MB)")

    # Transcribe speech into Tamil text
    try:
        def transcribe():
            return transcribe_tamil_audio(audio_bytes, language="ta")
        transcript = await asyncio.to_thread(transcribe)
    except Exception as exc:
        raise HTTPException(500, f"Speech recognition failed: {exc}") from exc

    if not transcript:
        raise HTTPException(400, "Could not detect clear speech in the recording. Please try speaking again.")

    # Detect mood from transcription
    detected_mood = mood if mood in MOODS else detect_mood_from_text(transcript)
    recommendations = songs_with_available_audio(
        get_recommendations_for_mood(detected_mood, limit=3)
    )

    # Generate Claude reply
    try:
        reply = await asyncio.to_thread(
            execute_claude_turn, transcript, detected_mood, recommendations
        )
    except Exception as exc:
        raise HTTPException(500, f"Claude interaction error: {exc}") from exc

    # Generate Spoken Voice reply
    audio_b64 = None
    if voice_enabled and reply:
        try:
            audio_b64 = await generate_voice(reply)
        except Exception as exc:
            print(f"[Warning] Voice generation error: {exc}", flush=True)

    return {
        "transcript": transcript,
        "reply": reply,
        "mood": detected_mood,
        "recommendations": recommendations,
        "audio_base64": audio_b64,
    }


# Mount static assets & serve frontend SPA
if (DIST_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=str(DIST_DIR / "assets")), name="static_assets")


@app.get("/yuvan-hero.png")
def serve_hero():
    hero_path = DIST_DIR / "yuvan-hero.png"
    if not hero_path.is_file():
        hero_path = BASE_DIR / "public" / "yuvan-hero.png"
    if hero_path.is_file():
        return FileResponse(hero_path, media_type="image/png")
    raise HTTPException(404, "Hero image not found")


@app.get("/")
def serve_root():
    index_file = DIST_DIR / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)
    return {"status": "online", "app": "Yuvan AI", "version": "1.0.0"}
