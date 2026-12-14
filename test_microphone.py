
import sounddevice as sd
import soundfile as sf
from faster_whisper import WhisperModel
from pathlib import Path

# Recording settings
SAMPLE_RATE = 16000
DURATION = 10

audio_path = Path(__file__).parent / "my_voice.wav"

print("Loading Whisper speech recognition model...")

# CPU-friendly model
model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8"
)

print("\nMicrophone ready!")
input("Press ENTER to start recording...")

print("\nRecording! Speak in Tamil now...")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32"
)

sd.wait()

sf.write(str(audio_path), audio, SAMPLE_RATE)

print("Recording completed!")
print("Converting your speech to text...")


segments, info = model.transcribe(
    audio.flatten(),
    language="ta",
    beam_size=5,
    vad_filter=True,
    initial_prompt=(
        "இது தமிழில் பேசப்படும் ஒரு இயல்பான உரையாடல். "
        "நண்பா, எனக்கு இன்னைக்கு ரொம்ப சோகமா இருக்கு. "
        "ஒரு நல்ல பாட்டு சொல்லு."
    )
)


transcription = " ".join(
    segment.text.strip() for segment in segments
)

print("\nDetected language:", info.language)
print("You said:", transcription or "(No speech detected)")
