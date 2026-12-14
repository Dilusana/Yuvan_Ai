
from pathlib import Path
import numpy as np
import soundfile as sf
from transformers import AutoModel

# Paths
project_dir = Path(r"E:\development\yuvan_ai_chatagent")
reference_audio = project_dir / "reference_12sec.wav"
output_audio = project_dir / "tamil_voice_test.wav"

# Reference transcript: must match the 12-second clip
reference_text = (
    "I take it as like I'm in a roller coaster or amusement park "
    "on a roller coaster ride."
)

# Tamil sentence to generate
tamil_text = "வணக்கம் நண்பா! எப்படி இருக்கீங்க? இன்னைக்கு என்ன பாட்டு கேட்கலாம்?"

print("Loading IndicF5...")
model = AutoModel.from_pretrained(
    "ai4bharat/IndicF5",
    trust_remote_code=True,
    local_files_only=True
)

print("Generating Tamil speech...")
audio = model(
    tamil_text,
    ref_audio_path=str(reference_audio),
    ref_text=reference_text
)

audio = np.asarray(audio)

if audio.dtype == np.int16:
    audio = audio.astype(np.float32) / 32768.0
else:
    audio = audio.astype(np.float32)

sf.write(str(output_audio), audio, 24000)

print("SUCCESS!")
print("Saved to:", output_audio)
