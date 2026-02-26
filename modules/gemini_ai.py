"""
gemini_ai.py  –  Google Gemini API integration
===============================================
Sends the lecture transcript to Gemini and returns structured study notes,
quiz questions, and key concepts.

Requires: GEMINI_API_KEY in .env (or as an environment variable).
"""

import os
import google.generativeai as genai
from prompts.templates import study_notes_prompt

# ──────────────────────────────────────────────
#  Configuration
# ──────────────────────────────────────────────
# The API key is loaded from the environment.  We configure it lazily
# (inside generate_notes) so the module can be imported even if the key
# is not yet set.

# Model to use – "gemini-2.0-flash" is fast & free-tier friendly.
GEMINI_MODEL = "gemini-2.0-flash"


def _configure_api():
    """Read the API key from the environment and configure the SDK."""
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. "
            "Add it to your .env file or export it as an environment variable."
        )
    genai.configure(api_key=api_key)


def generate_notes(transcript: str) -> str:
    """Send the transcript to Gemini and return Markdown study material.

    Parameters
    ----------
    transcript : str
        The full lecture transcript produced by Whisper.

    Returns
    -------
    str
        Markdown-formatted study notes, key concepts, and quiz questions.

    Raises
    ------
    ValueError   – if the API key is missing.
    Exception    – any Gemini API / network error (surfaced to caller).
    """
    # 1. Make sure the API is configured.
    _configure_api()

    # 2. Build the prompt using our template.
    prompt = study_notes_prompt(transcript)

    # 3. Create a GenerativeModel and send the request.
    model = genai.GenerativeModel(GEMINI_MODEL)

    # Safety settings are kept at defaults; adjust if needed.
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(
            temperature=0.4,       # Lower = more factual, less creative.
            max_output_tokens=4096,
        ),
    )

    # 4. Extract and return the text.
    #    Gemini may return multiple candidates; we take the first.
    if response and response.text:
        return response.text.strip()

    return "⚠️ Gemini returned an empty response. Please try again."
