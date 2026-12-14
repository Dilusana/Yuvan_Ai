"""Audio decoding and Faster-Whisper transcription module for Yuvan AI.
Safe against PyAV 19+ metadata_errors issues and handles WebM/WAV/MP3 formats smoothly.
"""

import sys
import os
from pathlib import Path
from typing import Optional, Union, Tuple
import numpy as np
import av
from faster_whisper import WhisperModel

# Global Whisper instance to avoid reloading overhead
_whisper_model: Optional[WhisperModel] = None


def get_whisper_model(model_size: str = "base") -> WhisperModel:
    global _whisper_model
    if _whisper_model is None:
        print(f"Loading Faster-Whisper ({model_size}) engine...", flush=True)
        _whisper_model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
            cpu_threads=2,
            num_workers=1
        )
        print("Faster-Whisper engine ready!", flush=True)
    return _whisper_model


def decode_audio_to_numpy(
    file_source: Union[str, Path, bytes],
    sampling_rate: int = 16000
) -> np.ndarray:
    """Safely decode any audio container (WebM, Opus, MP4, WAV, MP3) to 16kHz mono float32 numpy array.
    Avoids faster_whisper.audio.decode_audio which triggers PyAV metadata_errors deprecation.
    """
    if isinstance(file_source, bytes):
        import io
        container_input = io.BytesIO(file_source)
    else:
        container_input = str(file_source)

    try:
        with av.open(container_input, mode="r") as container:
            if not container.streams.audio:
                return np.zeros(0, dtype=np.float32)

            resampler = av.AudioResampler(
                format="s16",
                layout="mono",
                rate=sampling_rate
            )
            frames = []
            for frame in container.decode(audio=0):
                for r_frame in resampler.resample(frame):
                    frames.append(r_frame.to_ndarray().flatten())

            if not frames:
                return np.zeros(0, dtype=np.float32)

            audio_int16 = np.concatenate(frames)
            # Normalize to [-1.0, 1.0] float32
            return audio_int16.astype(np.float32) / 32768.0

    except Exception as exc:
        print(f"Error decoding audio container: {exc}", flush=True)
        raise RuntimeError(f"Could not decode audio data: {exc}") from exc


def transcribe_tamil_audio(
    audio_source: Union[str, Path, bytes, np.ndarray],
    language: str = "ta"
) -> str:
    """Transcribe speech into Tamil text using Faster-Whisper."""
    if isinstance(audio_source, np.ndarray):
        audio_data = audio_source
    else:
        audio_data = decode_audio_to_numpy(audio_source, sampling_rate=16000)

    if len(audio_data) == 0:
        return ""

    model = get_whisper_model("base")
    segments, info = model.transcribe(
        audio_data,
        language=language,
        beam_size=5,
        vad_filter=False
    )

    result_text = " ".join(seg.text.strip() for seg in segments).strip()
    return result_text
