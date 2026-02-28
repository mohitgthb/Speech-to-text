"""
transcriber.py  –  Whisper-based speech-to-text module
=====================================================
Uses OpenAI's open-source Whisper model (runs locally, no API key needed).
The model is downloaded once and cached automatically.

Supported formats: mp3, wav, m4a, flac, ogg, webm …
"""

import os
import shutil
import tempfile
import whisper
import streamlit as st

# ──────────────────────────────────────────────
#  Configuration
# ──────────────────────────────────────────────
# Model sizes: tiny (~39 M), base (~74 M), small (~244 M),
#              medium (~769 M), large (~1550 M)
# "base" gives a good balance of speed vs. accuracy for lectures.
DEFAULT_MODEL = os.getenv("WHISPER_MODEL", "base")


@st.cache_resource(show_spinner="Loading Whisper model …")
def _load_model(model_name: str = DEFAULT_MODEL):
    """Load and cache the Whisper model so it persists across reruns.

    Using @st.cache_resource ensures the (large) model object is
    loaded only once per Streamlit server session.
    """
    return whisper.load_model(model_name)


def transcribe_audio(audio_path: str, model_name: str = DEFAULT_MODEL) -> dict:
    """Transcribe an audio file and return the result dictionary.

    Parameters
    ----------
    audio_path : str
        Path to the audio file on disk.
    model_name : str
        Whisper model size to use (default from env var or "base").

    Returns
    -------
    dict  with keys:
        "text"     – full transcription string
        "language" – detected language code (e.g. "en")

    Raises
    ------
    FileNotFoundError  – if the audio file doesn't exist.
    RuntimeError       – if Whisper fails internally.
    """
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    # Whisper relies on ffmpeg to decode audio files.  Give a clear
    # message instead of the cryptic "system cannot find the file" error.
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "ffmpeg is not installed or not on PATH. "
            "Whisper needs ffmpeg to decode audio files.\n"
            "Install it with:  winget install Gyan.FFmpeg  (Windows) "
            "or  sudo apt install ffmpeg  (Linux) "
            "or  brew install ffmpeg  (macOS), then restart the app."
        )

    model = _load_model(model_name)

    # Whisper's transcribe() handles resampling internally.
    result = model.transcribe(audio_path, fp16=False)  # fp16=False for CPU safety

    return {
        "text": result.get("text", "").strip(),
        "language": result.get("language", "unknown"),
    }


def transcribe_uploaded_file(uploaded_file, model_name: str = DEFAULT_MODEL) -> dict:
    """Helper: save a Streamlit UploadedFile to a temp path, then transcribe.

    This avoids keeping the entire file in memory longer than needed.
    """
    # Determine the file extension so Whisper can infer format.
    suffix = os.path.splitext(uploaded_file.name)[1]  # e.g. ".mp3"

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        return transcribe_audio(tmp_path, model_name)
    finally:
        # Clean up the temp file after transcription.
        os.unlink(tmp_path)
