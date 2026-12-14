
import os
import asyncio
import subprocess
from pathlib import Path

import anthropic
import edge_tts

# Claude AI configuration
client = anthropic.Anthropic(
    api_key=os.environ["ANTHROPIC_API_KEY"]
)

MODEL_NAME = "claude-opus-4-6"

# Original Tamil male voice
VOICE = "ta-IN-ValluvarNeural"

OUTPUT_FILE = Path(__file__).parent / "ai_companion_reply.mp3"

SYSTEM_PROMPT = """
You are a friendly, caring Tamil music companion.

Personality:
- Speak naturally, like a close Tamil-speaking friend.
- Be warm, gentle, and emotionally supportive.
- Use conversational Tamil.
- Keep your replies short, around 2-3 sentences.
- If someone is sad, listen and comfort them.
- If appropriate, recommend a Tamil song.
- Do not pretend to be a real celebrity.
- Do not invent song titles or artists.

Important:
- Reply in Tamil script so text-to-speech can read it.
- Do not use emojis, Markdown, or English transliteration.
"""

async def speak(text):
    speech = edge_tts.Communicate(
        text=text,
        voice=VOICE,
        rate="-15%",
        pitch="-10Hz"
    )

    await speech.save(str(OUTPUT_FILE))

    # Open the audio file using Windows
    os.startfile(str(OUTPUT_FILE))


def main():
    print("Tamil AI Music Companion")
    print("Type 'exit' to quit.\n")

    history = []

    while True:
        user_message = input("\nYou: ").strip()

        if user_message.lower() in ("exit", "quit"):
            print("Goodbye, bro!")
            break

        if not user_message:
            continue

        try:
            history.append({
                "role": "user",
                "content": user_message
            })

            response = client.messages.create(
                model=MODEL_NAME,
                max_tokens=350,
                system=SYSTEM_PROMPT,
                messages=history
            )

            reply = "".join(
                block.text
                for block in response.content
                if block.type == "text"
            ).strip()

            print("\nAI Companion:", reply)

            history.append({
                "role": "assistant",
                "content": reply
            })

            asyncio.run(speak(reply))

        except Exception as error:
            print("\nError:", error)

            # Remove the unanswered user message
            if history and history[-1]["role"] == "user":
                history.pop()


if __name__ == "__main__":
    main()
