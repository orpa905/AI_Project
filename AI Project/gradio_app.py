# ensure environment variables from .env are loaded before other modules import them
from dotenv import load_dotenv # type: ignore
load_dotenv()

#VoiceBot UI with Gradio
import os
import gradio as gr  # type: ignore

from brain_of_the_doctor import encode_image, analyze_image_with_query, GROQ_API_KEY as BRAIN_GROQ_KEY
from voice_of_the_patient import record_audio, transcribe_with_groq
from voice_of_the_doctor import text_to_speech_with_gtts, text_to_speech_with_elevenlabs

#load_dotenv()

system_prompt="""You have to act as a professional doctor, i know you are not but this is for learning purpose. 
            What's in this image?. Do you find anything wrong with it medically? 
            If you make a differential, suggest some remedies for them. Donot add any numbers or special characters in 
            your response. Your response should be in one long paragraph. Also always answer as if you are answering to a real person.
            Donot say 'In the image I see' but say 'With what I see, I think you have ....'
            Dont respond as an AI model in markdown, your answer should mimic that of an actual doctor not an AI bot, 
            Keep your answer concise (max 2 sentences). No preamble, start your answer right away please"""


def process_inputs(audio_filepath, image_filepath):
    # Defensive checks: Gradio may pass None if no audio was recorded in the UI.
    if not audio_filepath:
        return "", "No audio captured", None

    # transcribe_with_groq(stt_model, audio_filepath, GROQ_API_KEY)
    try:
        speech_to_text_output = transcribe_with_groq(
            "whisper-large-v3",
            audio_filepath,
            os.environ.get("GROQ_API_KEY"),
        )
    except Exception as e:
        # Return a helpful error message in the UI instead of crashing.
        return "", f"Transcription failed: {e}", None

    # Handle the image input
    if image_filepath:
        # pass the API key explicitly to the analyze function
        doctor_response = analyze_image_with_query(
            query=system_prompt+speech_to_text_output,
            encoded_image=encode_image(image_filepath),
            model="meta-llama/llama-4-scout-17b-16e-instruct", 
            api_key=BRAIN_GROQ_KEY,
        )
    else:
        doctor_response = "No image provided for me to analyze"

    try:
        voice_of_doctor = text_to_speech_with_elevenlabs(input_text=doctor_response, output_filepath="final.mp3")
    except Exception as e:
        # If TTS fails, show message but still return the doctor's text
        voice_of_doctor = None
        doctor_response = f"{doctor_response}\n\n(TTS failed: {e})"

    return speech_to_text_output, doctor_response, voice_of_doctor


# Create the interface
iface = gr.Interface(
    fn=process_inputs,
    inputs=[
    # Use `sources=["microphone"]` (installed Gradio expects this name).
    gr.Audio(sources=["microphone"], type="filepath", label="Patient Voice"),
        gr.Image(type="filepath")
    ],
    outputs=[
        gr.Textbox(label="Speech to Text"),
        gr.Textbox(label="Doctor's Response"),
        # Expect the function to return a filepath to the generated audio.
        gr.Audio(label="Doctor's Voice", type="filepath")
    ],
    title="AI Doctor with Vision and Voice"
)

if __name__ == '__main__':
    # Only launch when run directly
    iface.launch(debug=True)

#http://127.0.0.1:7860