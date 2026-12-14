
import asyncio
import edge_tts

async def main():
    text = (
        "டேய் நண்பா, என்ன ஆச்சு? "
        "கவலைப்படாதே. நான் உன் கூட இருக்கேன்."
    )

    voice = "ta-IN-ValluvarNeural"

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate="-15%",
        pitch="-10Hz"
    )

    await communicate.save("companion_voice.mp3")
    print("Voice generated successfully!")

asyncio.run(main())
