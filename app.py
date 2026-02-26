"""
app.py  –  Lecture Voice-to-Notes Generator  (main Streamlit application)
=========================================================================
Run with:   streamlit run app.py

Features
--------
1. Upload lecture audio (mp3 / wav / m4a) or record directly in-browser.
2. Transcribe audio using OpenAI Whisper (runs locally).
3. Generate structured study notes, key concepts & quiz via Google Gemini.
4. Display everything inside the app with download-as-PDF support.
5. Session state keeps results across reruns so users don't reprocess.
"""

# ── Standard library ────────────────────────────────────────
import os
import sys

# ── Third-party ─────────────────────────────────────────────
import streamlit as st
from dotenv import load_dotenv

# ── Project modules ─────────────────────────────────────────
from modules.transcriber import transcribe_uploaded_file, transcribe_audio
from modules.gemini_ai import generate_notes
from modules.pdf_generator import generate_pdf
from modules.audio_recorder import render_recorder

# ── Load environment variables from .env ────────────────────
load_dotenv()

# ── App-wide constants ──────────────────────────────────────
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "50"))
ALLOWED_TYPES = ["mp3", "wav", "m4a"]


# ═════════════════════════════════════════════════════════════
#  Page configuration (must be the FIRST Streamlit command)
# ═════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Lecture Voice-to-Notes",
    page_icon="🎓",
    layout="wide",
)


# ═════════════════════════════════════════════════════════════
#  Helper: initialise session state keys
# ═════════════════════════════════════════════════════════════
def _init_state():
    """Create default session-state entries if they don't exist yet."""
    defaults = {
        "transcript": None,        # Raw transcription text
        "language": None,          # Detected language
        "notes_md": None,          # Gemini-generated Markdown
        "pdf_bytes": None,         # Cached PDF bytes
        "processing": False,       # Guard flag for double-clicks
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


_init_state()


# ═════════════════════════════════════════════════════════════
#  Sidebar
# ═════════════════════════════════════════════════════════════
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/graduation-cap.png", width=72)
    st.title("🎓 Voice-to-Notes")
    st.markdown(
        "Upload or record a lecture, and get **AI-generated study notes**, "
        "**quiz questions**, and a **downloadable PDF** — all in one click."
    )
    st.divider()

    # ── Optional: let users paste their Gemini key at runtime ──
    user_key = st.text_input(
        "Gemini API Key (optional)",
        type="password",
        help="If not set in .env, paste it here. It won't be stored.",
    )
    if user_key:
        os.environ["GEMINI_API_KEY"] = user_key

    st.divider()
    st.caption("Built with Streamlit • Whisper • Gemini")

    # ── Reset button ──
    if st.button("🔄  Start Over"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


# ═════════════════════════════════════════════════════════════
#  Main area – tabs for Upload vs Record
# ═════════════════════════════════════════════════════════════
st.header("📝 Lecture Voice-to-Notes Generator")

tab_upload, tab_record = st.tabs(["📁  Upload Audio", "🎙️  Record Audio"])

audio_path: str | None = None  # Will hold the file path to process.

# ─────────────────── Tab 1: Upload ───────────────────────────
with tab_upload:
    uploaded = st.file_uploader(
        "Choose a lecture audio file",
        type=ALLOWED_TYPES,
        help=f"Max size: {MAX_UPLOAD_MB} MB.  Supported: {', '.join(ALLOWED_TYPES)}",
    )

    if uploaded:
        # ── Size guard ──
        file_mb = uploaded.size / (1024 * 1024)
        if file_mb > MAX_UPLOAD_MB:
            st.error(
                f"⚠️ File is {file_mb:.1f} MB — exceeds the {MAX_UPLOAD_MB} MB limit. "
                "Please upload a shorter clip or compress the file."
            )
            uploaded = None
        else:
            st.audio(uploaded, format=f"audio/{uploaded.name.split('.')[-1]}")
            st.success(f"✅ **{uploaded.name}** ({file_mb:.1f} MB) — ready to process.")

# ─────────────────── Tab 2: Record ───────────────────────────
with tab_record:
    recorded_path = render_recorder()
    if recorded_path and os.path.isfile(recorded_path):
        st.audio(recorded_path, format="audio/wav")
        audio_path = recorded_path


# ═════════════════════════════════════════════════════════════
#  Process button
# ═════════════════════════════════════════════════════════════
st.divider()

# Decide what source to use (upload takes priority).
can_process = uploaded is not None or audio_path is not None

if can_process and st.session_state.transcript is None:
    if st.button("🚀  Transcribe & Generate Notes", type="primary", use_container_width=True):
        st.session_state.processing = True

        # ── Step 1: Transcribe ──────────────────────────────
        with st.status("Transcribing audio with Whisper …", expanded=True) as status:
            try:
                if uploaded:
                    result = transcribe_uploaded_file(uploaded)
                else:
                    result = transcribe_audio(audio_path)

                st.session_state.transcript = result["text"]
                st.session_state.language = result["language"]
                status.update(label="✅ Transcription complete!", state="complete")
            except Exception as exc:
                status.update(label="❌ Transcription failed", state="error")
                st.error(f"Whisper error: {exc}")
                st.session_state.processing = False
                st.stop()

        # ── Step 2: Generate notes with Gemini ──────────────
        with st.status("Generating notes with Gemini AI …", expanded=True) as status:
            try:
                notes = generate_notes(st.session_state.transcript)
                st.session_state.notes_md = notes
                status.update(label="✅ Notes generated!", state="complete")
            except Exception as exc:
                status.update(label="❌ Gemini request failed", state="error")
                st.error(f"Gemini error: {exc}")
                st.session_state.processing = False
                st.stop()

        # ── Step 3: Pre-generate PDF ────────────────────────
        with st.spinner("Building PDF …"):
            st.session_state.pdf_bytes = generate_pdf(
                st.session_state.notes_md,
                st.session_state.transcript,
            )

        st.session_state.processing = False
        st.rerun()  # Force a clean rerun so results render below.


# ═════════════════════════════════════════════════════════════
#  Display results (persisted via session state)
# ═════════════════════════════════════════════════════════════
if st.session_state.transcript:
    st.divider()

    # ── Transcript expander ─────────────────────────────────
    with st.expander("📄  Full Transcript", expanded=False):
        lang = st.session_state.language or "unknown"
        st.caption(f"Detected language: **{lang}**")
        st.text_area(
            "Transcript",
            st.session_state.transcript,
            height=250,
            disabled=True,
            label_visibility="collapsed",
        )

    # ── Study notes ─────────────────────────────────────────
    if st.session_state.notes_md:
        st.subheader("📚 AI-Generated Study Notes")
        st.markdown(st.session_state.notes_md, unsafe_allow_html=False)

    # ── PDF download ────────────────────────────────────────
    if st.session_state.pdf_bytes:
        st.divider()
        st.download_button(
            label="⬇️  Download Notes as PDF",
            data=st.session_state.pdf_bytes,
            file_name="lecture_notes.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    # ── Word-cloud enhancement teaser ───────────────────────
    st.divider()
    st.caption(
        "💡 **Optional enhancement:** Add a word-cloud visualisation of the "
        "transcript — see README for instructions."
    )
