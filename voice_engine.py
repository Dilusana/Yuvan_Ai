"""Text-to-Speech Engine for Yuvan AI.
Provides high-quality Tamil speech using Microsoft Edge TTS (ta-IN-ValluvarNeural)
with optional IndicF5 local synthesis and automatic fallback.
"""

import asyncio
import base64
import json
import os
import tempfile
from pathlib import Path
import edge_tts

PROJECT_DIR = Path(__file__).resolve().parent

INDICF5_PYTHON = (
    PROJECT_DIR / "praxy" / "IndicF5"
    / ".venv_indicf5" / "Scripts" / "python.exe"
)
INDICF5_WORKER = PROJECT_DIR / "indicf5_engine.py"

# Default to reliable edge TTS
VOICE_PROVIDER = os.getenv("VOICE_PROVIDER", "edge").lower()
EDGE_VOICE = os.getenv("EDGE_VOICE", "ta-IN-ValluvarNeural")
EDGE_RATE = os.getenv("EDGE_RATE", "-8%")
EDGE_PITCH = os.getenv("EDGE_PITCH", "-5Hz")

_worker = None
_worker_lock = asyncio.Lock()


async def start_indicf5_worker():
    global _worker

    if _worker is not None and _worker.returncode is None:
        return _worker

    if not INDICF5_PYTHON.is_file():
        raise FileNotFoundError(f"Python missing: {INDICF5_PYTHON}")

    _worker = await asyncio.create_subprocess_exec(
        str(INDICF5_PYTHON),
        str(INDICF5_WORKER),
        "--worker",
        cwd=str(PROJECT_DIR),
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=None,
    )

    try:
        async def wait_until_ready():
            while True:
                line = await _worker.stdout.readline()
                if not line:
                    raise RuntimeError("IndicF5 worker exited before becoming ready")
                message = line.decode("utf-8", errors="replace").strip()
                if message == "WORKER_READY":
                    return
                print(f"IndicF5 startup: {message}", flush=True)

        await asyncio.wait_for(wait_until_ready(), timeout=300)
    except Exception:
        await stop_indicf5_worker()
        raise

    print("IndicF5 worker ready!", flush=True)
    return _worker


async def stop_indicf5_worker():
    global _worker
    process = _worker
    _worker = None

    if process is not None and process.returncode is None:
        if process.stdin is not None:
            process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), timeout=5)
        except asyncio.TimeoutError:
            process.terminate()
            try:
                await asyncio.wait_for(process.wait(), timeout=5)
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()

    if process is not None and process.stdout is not None:
        await process.stdout.read()


async def generate_indicf5_voice(text: str) -> str:
    async with _worker_lock:
        process = await start_indicf5_worker()
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            output_path = Path(tmp.name)

        try:
            safe_text = text.encode("utf-8", errors="replace").decode("utf-8")
            request = {"text": safe_text, "output_path": str(output_path)}
            process.stdin.write((json.dumps(request, ensure_ascii=False) + "\n").encode("utf-8"))
            await process.stdin.drain()

            response_line = await asyncio.wait_for(process.stdout.readline(), timeout=120)
            if not response_line:
                raise RuntimeError("IndicF5 worker exited unexpectedly")

            response = json.loads(response_line.decode("utf-8"))
            if response.get("status") != "success":
                raise RuntimeError(response.get("message", "Unknown IndicF5 error"))

            if not output_path.is_file() or output_path.stat().st_size == 0:
                raise RuntimeError("IndicF5 produced no audio")

            return base64.b64encode(output_path.read_bytes()).decode("ascii")
        except Exception:
            await stop_indicf5_worker()
            raise
        finally:
            output_path.unlink(missing_ok=True)


async def generate_edge_voice(text: str) -> str:
    """Generate crystal-clear Tamil speech using Edge TTS ta-IN-ValluvarNeural."""
    # Strip emojis and Markdown to ensure clean TTS pronunciation
    clean_text = text.replace("*", "").replace("#", "").replace("`", "").strip()
    if not clean_text:
        clean_text = "வணக்கம் நண்பா!"

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        output_path = Path(tmp.name)

    try:
        tts = edge_tts.Communicate(
            text=clean_text,
            voice=EDGE_VOICE,
            rate=EDGE_RATE,
            pitch=EDGE_PITCH,
        )
        await tts.save(str(output_path))
        return base64.b64encode(output_path.read_bytes()).decode("ascii")
    finally:
        output_path.unlink(missing_ok=True)


async def generate_voice(text: str) -> str:
    """Generate base64 encoded audio for Tamil text with reliable fallback."""
    provider = os.getenv("VOICE_PROVIDER", VOICE_PROVIDER).lower()

    if provider == "indicf5":
        try:
            return await generate_indicf5_voice(text)
        except Exception as exc:
            print(f"[Warning] IndicF5 generation failed: {exc}. Falling back to Edge TTS.", flush=True)

    # Edge TTS is standard & reliable
    return await generate_edge_voice(text)
