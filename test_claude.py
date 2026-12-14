
import os
from anthropic import Anthropic

client = Anthropic(
    api_key=os.environ.get("apikey_01JvAMXYVUuETpWLhiEySZYU")
)

# Use the model ID that worked in your previous test
MODEL_NAME = "claude-opus-4-6"

SYSTEM_PROMPT = """
You are my Tamil Music AI Companion and supportive friend.

- Speak naturally in Tamil and Tanglish.
- Be warm, caring, friendly, and occasionally playful.
- Understand love, heartbreak, loneliness, happiness, and friendship.
- Remember details from the conversation history provided to you.
- Recommend Yuvan Shankar Raja songs when appropriate.
- Never pretend to be the real Yuvan Shankar Raja.
- Keep replies natural and reasonably short.
"""

# Stores the conversation while this program is running
conversation_history = []

print("🎧 Tamil Music Companion")
print("Talk naturally with me, bro!")
print("Type 'exit' to finish.\n")

while True:
    message = input("You: ").strip()

    if message.lower() == "exit":
        print("Companion: Seri bro! Talk to you later. ❤️")
        break

    if not message:
        continue

    # Add your message to the conversation
    conversation_history.append({
        "role": "user",
        "content": message
    })

    try:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=conversation_history
        )

        reply = "".join(
            block.text
            for block in response.content
            if block.type == "text"
        )

        # Save the AI response so it can follow the conversation
        conversation_history.append({
            "role": "assistant",
            "content": reply
        })

        print("\nCompanion:", reply, "\n")

    except Exception as error:
        # Remove the unanswered message if the request fails
        conversation_history.pop()

        print("\nSomething went wrong.")
        print(type(error).__name__, str(error), "\n")
