# voice.py
# Audio processing module: speech-to-text and text-to-speech.

from openai import AsyncOpenAI

from config import OPENAI_API_KEY

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def transcribe_voice(file_path) -> str:
    try:
        with open(file_path, "rb") as audio_file:
            transcription = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
            )
        return transcription.text
    except Exception as e:
        print(f"Transcription Error: {e}")
        return ""


async def text_to_speech(text: str, output_path: str):
    try:
        async with client.audio.speech.with_streaming_response.create(
            model="gpt-4o-mini-tts",
            voice="alloy",
            input=text,
        ) as response:
            await response.stream_to_file(output_path)
    except Exception as e:
        print(f"TTS Error: {e}")
