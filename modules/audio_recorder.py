"""
audio_recorder.py  –  Record audio directly inside Streamlit
============================================================
Uses streamlit-webrtc to capture microphone input from the browser
and save it as a WAV file that Whisper can transcribe.

NOTE: streamlit-webrtc requires a TURN/STUN server for deployment;
      locally it works out of the box.
"""

import os
import tempfile
import queue
import numpy as np

# pydub for audio conversion
from pydub import AudioSegment

import streamlit as st

# We try to import streamlit_webrtc.  If it's not installed the app
# still works — only the "Record" tab will be disabled.
try:
    from streamlit_webrtc import webrtc_streamer, WebRtcMode, AudioProcessorBase
    import av
    WEBRTC_AVAILABLE = True
except ImportError:
    WEBRTC_AVAILABLE = False


class AudioRecorder(AudioProcessorBase):  # type: ignore[misc]
    """Collects raw audio frames from the browser microphone."""

    def __init__(self):
        self.audio_frames: list = []

    def recv(self, frame: "av.AudioFrame") -> "av.AudioFrame":
        """Called for each incoming audio frame."""
        self.audio_frames.append(frame)
        return frame


def render_recorder() -> str | None:
    """Render the in-browser audio recorder and return the path to a
    temporary WAV file when the user stops recording.

    Returns None if no recording was made or webrtc is unavailable.
    """
    if not WEBRTC_AVAILABLE:
        st.warning(
            "🎙️ Live recording requires **streamlit-webrtc**. "
            "Install it with: `pip install streamlit-webrtc av`"
        )
        return None

    st.info("Click **START** to begin recording. Click **STOP** when done.")

    webrtc_ctx = webrtc_streamer(
        key="lecture-recorder",
        mode=WebRtcMode.SENDONLY,
        audio_receiver_size=4096,
        media_stream_constraints={"audio": True, "video": False},
    )

    if webrtc_ctx.audio_receiver:
        st.write("🔴  Recording in progress …")

    # After the user clicks STOP, we can grab frames.
    if "recorded_audio_path" not in st.session_state:
        st.session_state.recorded_audio_path = None

    if st.button("💾  Save Recording"):
        if webrtc_ctx.audio_receiver:
            try:
                audio_frames = webrtc_ctx.audio_receiver.get_frames(timeout=1)
            except queue.Empty:
                audio_frames = []

            if audio_frames:
                # Combine all frames into one WAV file.
                combined = AudioSegment.empty()
                for frame in audio_frames:
                    sound = AudioSegment(
                        data=frame.to_ndarray().tobytes(),
                        sample_width=frame.format.bytes,
                        frame_rate=frame.sample_rate,
                        channels=len(frame.layout.channels),
                    )
                    combined += sound

                # Export to a temp WAV file.
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
                combined.export(tmp.name, format="wav")
                st.session_state.recorded_audio_path = tmp.name
                st.success("✅ Recording saved! Ready to transcribe.")
            else:
                st.warning("No audio frames captured. Try recording again.")
        else:
            st.warning("Please record some audio first.")

    return st.session_state.get("recorded_audio_path")
