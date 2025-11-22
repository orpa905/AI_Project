# if you dont use pipenv uncomment the following:
# from dotenv import load_dotenv
# load_dotenv()

#Step1a: Setup Text to Speech–TTS–model with gTTS
import os
from gtts import gTTS # type: ignore

def text_to_speech_with_gtts_old(input_text, output_filepath):
    language="en"

    audioobj= gTTS(
        text=input_text,
        lang=language,
        slow=False
    )
    audioobj.save(output_filepath)


# Example usage is guarded under __main__ to avoid side-effects during imports.
def _example_usage_gtts_old():
    input_text = "Hi this is Ai with Saad!"
    text_to_speech_with_gtts_old(input_text=input_text, output_filepath="gtts_testing.mp3")

#Step1b: Setup Text to Speech–TTS–model with ElevenLabs
import elevenlabs # type: ignore
from elevenlabs.client import ElevenLabs # type: ignore

ELEVENLABS_API_KEY=os.environ.get("ELEVEN_API_KEY")

def text_to_speech_with_elevenlabs_old(input_text, output_filepath):
    client=ElevenLabs(api_key=ELEVENLABS_API_KEY)
    audio=client.generate(
        text= input_text,
        voice= "Aria",
        output_format= "mp3_22050_32",
        model= "eleven_turbo_v2"
    )
    elevenlabs.save(audio, output_filepath)

#text_to_speech_with_elevenlabs_old(input_text, output_filepath="elevenlabs_testing.mp3") 

#Step2: Use Model for Text output to Voice

import subprocess
import platform

def text_to_speech_with_gtts(input_text, output_filepath):
    language="en"
    # Save TTS output to a file and return its path. Do not attempt to autoplay
    audioobj = gTTS(
        text=input_text,
        lang=language,
        slow=False
    )
    audioobj.save(output_filepath)
    return output_filepath


def _example_usage_gtts():
    input_text = "Hi this is Ai with Saad, autoplay testing!"
    # text_to_speech_with_gtts(input_text=input_text, output_filepath="gtts_testing_autoplay.mp3")


def text_to_speech_with_elevenlabs(input_text, output_filepath):
    # If ElevenLabs key is missing or invalid, fall back to gTTS.
    if not ELEVENLABS_API_KEY:
        print("ELEVENLABS_API_KEY not set — falling back to gTTS for TTS.")
        return text_to_speech_with_gtts(input_text, output_filepath)

    try:
        client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
        audio = client.generate(
            text=input_text,
            voice="Aria",
            output_format="mp3_22050_32",
            model="eleven_turbo_v2",
        )
        elevenlabs.save(audio, output_filepath)
        return output_filepath
    except Exception as e:
        # Print the error and fallback to gTTS so the app remains usable.
        print(f"ElevenLabs TTS failed ({e}) — falling back to gTTS.")
        return text_to_speech_with_gtts(input_text, output_filepath)

def _example_usage_elevenlabs():
    # text_to_speech_with_elevenlabs(input_text, output_filepath="elevenlabs_testing_autoplay.mp3")
    pass


if __name__ == "__main__":
    # Run example usages when executed directly (not on import)
    _example_usage_gtts_old()
    _example_usage_gtts()
    _example_usage_elevenlabs()