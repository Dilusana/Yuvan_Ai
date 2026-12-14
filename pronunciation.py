import re

ENGLISH_TO_TAMIL = {
    "hello": "ஹலோ",
    "hi": "ஹாய்",
    "today": "டுடே",
    "music": "மியூசிக்",
    "friend": "ஃப்ரெண்ட்",
    "bro": "ப்ரோ",
    "chill": "சில்",
    "mood": "மூட்",
    "happy": "ஹேப்பி",
    "sad": "சாட்",
    "love": "லவ்",
    "song": "சாங்",
    "sorry": "சாரி",
    "okay": "ஓகே",
    "relax": "ரிலாக்ஸ்",
    "please": "ப்ளீஸ்",
    "thank": "தேங்க்",
    "you": "யூ",
}

def prepare_speech_text(text: str) -> str:
    def replace_word(match):
        word = match.group(0)
        return ENGLISH_TO_TAMIL.get(word.lower(), word)

    return re.sub(r"[A-Za-z]+", replace_word, text)
import os
from anthropic import Anthropic

def prepare_speech_text_ai(text: str) -> str:
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    response = client.messages.create(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5"),
        max_tokens=1000,
    
        system=(
            "You are a Tamil phonetic transliteration engine for text-to-speech. "
            "Convert the input into natural spoken Tamil-script text. "
            "Preserve every word, meaning, name, and sentence order. "
            "Convert English words into Tamil-script phonetic equivalents. "
            "Keep existing Tamil words unchanged. "
            "Do not translate English into Tamil; transliterate its sounds. "
            "For example: 'Hello bro, today music is my mood' becomes "
            "'ஹலோ ப்ரோ, டுடே மியூசிக் இஸ் மை மூட்'. "
            "Return ONLY the converted text. No explanations."
        ),
        messages=[
            {"role": "user", "content": text}
        ],
    )

    result = "".join(
        block.text
        for block in response.content
        if block.type == "text"
    ).strip()

    if not result:
        raise RuntimeError("Claude returned empty pronunciation text")

    return result