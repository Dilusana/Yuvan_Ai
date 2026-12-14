
import os
import anthropic

api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    raise RuntimeError(
        "ANTHROPIC_API_KEY is missing. Check your existing Claude setup."
    )

client = anthropic.Anthropic(api_key=api_key)

print("Claude API key detected successfully.")

# Replace this with the exact model ID that worked in your previous test
MODEL_NAME = "claude-opus-4-6"

response = client.messages.create(
    model=MODEL_NAME,
    max_tokens=200,
    messages=[
        {
            "role": "user",
            "content": (
                "You are my warm, emotional Tamil music companion. "
                "Reply naturally in Tamil mixed with English. "
                "Imagine I tell you: 'Bro, inniku romba sad ah irukken.' "
                "Comfort me like a close friend and suggest one suitable "
                "Yuvan Shankar Raja song. Do not quote song lyrics."
            ),
        }
    ],
)

for block in response.content:
    if block.type == "text":
        print("\n🎧 Tamil Music Companion:\n")
        print(block.text)
