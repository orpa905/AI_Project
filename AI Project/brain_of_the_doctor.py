# brain_of_the_doctor.py
"""
Small, side-effect-free wrapper around Groq multimodal chat for the Gradio app.

Exposes:
- GROQ_API_KEY (reads from environment)
- encode_image(image_path) -> base64 string
- analyze_image_with_query(query, encoded_image, model, api_key=None) -> completion text

This module intentionally does not execute any network calls at import time.
"""

import os
import base64
from typing import Optional

# Public name expected by gradio_app.py
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")


def encode_image(image_path: str) -> str:
    """Read an image file and return a base64-encoded data string.

    Args:
        image_path: Path to an image file.

    Returns:
        base64-encoded image (str)
    """
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def analyze_image_with_query(query: str, encoded_image: str, model: str, api_key: Optional[str] = None):
    """Call Groq chat completions with a text+image message and return the assistant content.

    Args:
        query: The user's text prompt.
        encoded_image: Base64-encoded image string (no data: prefix required).
        model: Model name to use (e.g. 'meta-llama/llama-4-scout-17b-16e-instruct').
        api_key: Optional API key to override environment variable.

    Returns:
        The text content of the assistant response (could be str, list or dict depending on model API).
    """
    try:
        from groq import Groq
    except Exception:
        raise

    key_to_use = api_key or GROQ_API_KEY
    client = Groq(api_key=key_to_use) if key_to_use else Groq()

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": query},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{encoded_image}"},
                },
            ],
        }
    ]

    chat_completion = client.chat.completions.create(messages=messages, model=model)

    # The Groq SDK returns structured content; return it directly. The caller (gradio app)
    # converts to string when needed. If the object has a `.choices[0].message.content`,
    # extract that.
    try:
        return chat_completion.choices[0].message.content
    except Exception:
        # Fallback: return the full completion object
        return chat_completion

