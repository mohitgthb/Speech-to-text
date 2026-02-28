# 🎓 Lecture Voice-to-Notes Generator

> Upload or record a lecture → get **AI-generated study notes**, **quiz questions**, and a **downloadable PDF** — powered by Whisper + Gemini.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.41-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📁 Audio Upload | Upload mp3, wav, or m4a lecture recordings |
| 🎙️ Live Recording | Record audio directly in the browser |
| 🗣️ Transcription | Whisper converts speech to text (runs locally) |
| 📚 Study Notes | Gemini AI produces structured headings + bullet points |
| ❓ Quiz Questions | 5 multiple-choice questions auto-generated |
| 🔑 Key Concepts | Top concepts with one-line explanations |
| 📄 PDF Export | One-click download of notes as a PDF |
| 💾 Session State | Results persist without reprocessing |

---

## 📂 Project Structure

```
Speech-to-text/
├── .streamlit/
│   └── config.toml          # Streamlit theme & upload limits
├── modules/
│   ├── __init__.py
│   ├── transcriber.py        # Whisper speech-to-text
│   ├── gemini_ai.py          # Gemini API integration
│   ├── pdf_generator.py      # PDF export with fpdf2
│   └── audio_recorder.py     # In-browser mic recording
├── prompts/
│   ├── __init__.py
│   └── templates.py          # Prompt templates for Gemini
├── app.py                    # Main Streamlit application
├── requirements.txt
├── .env.example              # Template for environment variables
└── README.md                 # You are here
```

---

## 🚀 Setup Instructions (Step-by-Step)

### 1. Prerequisites

- **Python 3.10+** installed ([download](https://www.python.org/downloads/))
- **FFmpeg** installed and on PATH (required by Whisper to decode mp3/wav/m4a files)

  <details>
  <summary><strong>Windows — Install FFmpeg</strong> (click to expand)</summary>

  **Option A — winget (recommended, easiest):**
  ```powershell
  winget install Gyan.FFmpeg
  ```

  **Option B — manual install:**
  1. Download the latest **release build** from https://www.gyan.dev/ffmpeg/builds/ (choose `ffmpeg-release-essentials.zip`).
  2. Extract the zip to a permanent location, e.g. `C:\ffmpeg`.
  3. Add `C:\ffmpeg\bin` to your **System PATH**:
     - Press `Win + R` → type `sysdm.cpl` → **Advanced** tab → **Environment Variables**.
     - Under **System variables**, select `Path` → **Edit** → **New** → paste `C:\ffmpeg\bin`.
     - Click **OK** on all dialogs.
  4. **Restart your terminal / VS Code** so the new PATH takes effect.

  </details>

  <details>
  <summary><strong>macOS — Install FFmpeg</strong></summary>

  ```bash
  brew install ffmpeg
  ```
  </details>

  <details>
  <summary><strong>Linux — Install FFmpeg</strong></summary>

  ```bash
  # Debian / Ubuntu
  sudo apt update && sudo apt install ffmpeg

  # Fedora
  sudo dnf install ffmpeg
  ```
  </details>

  **Verify the installation** (all platforms):
  ```bash
  ffmpeg -version
  ```
  If you see version info, you're good. If you get *"not recognized"* or *"command not found"*, FFmpeg is not on your PATH — revisit the steps above.

- **Google Gemini API key** — get one free at https://aistudio.google.com/app/apikey

### 2. Clone / download the project

```bash
cd d:\PROJECTS\Speech-to-text
```

### 3. Create a virtual environment

```bash
python -m venv venv

# Activate it:
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 4. Install dependencies

```bash
# Install PyTorch first (CPU version — much smaller download)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Then install the rest
pip install -r requirements.txt
```

> **GPU users:** Replace the PyTorch line with the CUDA version from https://pytorch.org/get-started/locally/

### 5. Configure environment variables

```bash
# Copy the example file and fill in your key
copy .env.example .env        # Windows
# cp .env.example .env        # macOS / Linux
```

Open `.env` and set:
```
GEMINI_API_KEY=your-actual-gemini-api-key
WHISPER_MODEL=base
MAX_UPLOAD_MB=50
```

### 6. Run the application

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501** 🎉

---

## 🖥️ How to Use

1. **Upload** a lecture audio file (mp3 / wav / m4a) **or** switch to the **Record** tab and speak into your microphone.
2. Click **🚀 Transcribe & Generate Notes**.
3. Wait for Whisper to transcribe and Gemini to generate notes (progress shown in real time).
4. View the **transcript**, **study notes**, **key concepts**, and **quiz questions** inside the app.
5. Click **⬇️ Download Notes as PDF** to save everything.
6. Use **🔄 Start Over** in the sidebar to reset and try another lecture.

---

## ⚙️ Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | *(required)* | Your Google Gemini API key |
| `WHISPER_MODEL` | `base` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large` |
| `MAX_UPLOAD_MB` | `50` | Maximum upload file size in MB |

You can also paste your Gemini API key directly in the sidebar at runtime.

---

## 🧠 How It Works (Architecture)

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Audio Input │────▶│   Whisper    │────▶│   Gemini AI  │
│ (upload/mic) │     │ (local STT)  │     │ (cloud API)  │
└──────────────┘     └──────┬───────┘     └──────┬───────┘
                            │                     │
                       transcript            study notes
                            │               quiz + concepts
                            ▼                     ▼
                     ┌──────────────────────────────┐
                     │     Streamlit UI + PDF Gen    │
                     └──────────────────────────────┘
```

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| `FileNotFoundError: ffmpeg` / `The system cannot find the file specified` | Install FFmpeg and make sure it's on your PATH (see Prerequisites above). **Restart your terminal** after installing. |
| `GEMINI_API_KEY is not set` | Add it to `.env` or paste in the sidebar |
| Whisper is slow | Use `WHISPER_MODEL=tiny` for faster (less accurate) results |
| Upload size error | Increase `MAX_UPLOAD_MB` in `.env` and `.streamlit/config.toml` |
| `ModuleNotFoundError` | Make sure your venv is activated and run `pip install -r requirements.txt` |

---

## 💡 Optional Enhancement: Word Cloud Visualization

**Easy to add, looks impressive in demos.**

### Steps:

1. Install the library:
   ```bash
   pip install wordcloud matplotlib
   ```

2. Add this to `app.py` after the notes display section:

   ```python
   from wordcloud import WordCloud
   import matplotlib.pyplot as plt

   if st.session_state.transcript:
       st.subheader("☁️ Word Cloud")
       wc = WordCloud(width=800, height=400, background_color="white").generate(
           st.session_state.transcript
       )
       fig, ax = plt.subplots(figsize=(10, 5))
       ax.imshow(wc, interpolation="bilinear")
       ax.axis("off")
       st.pyplot(fig)
   ```

This adds a visual word-frequency map of the lecture — great for quick topic identification and very eye-catching in presentations.

---

## 📜 License

This project is open-source under the **MIT License**. Free to use for internship submissions, portfolios, and learning.

---

## 🙏 Acknowledgements

- [OpenAI Whisper](https://github.com/openai/whisper) – open-source speech recognition
- [Google Gemini](https://ai.google.dev/) – generative AI API
- [Streamlit](https://streamlit.io/) – Python web-app framework
- [fpdf2](https://py-pdf.github.io/fpdf2/) – PDF generation
# Speech-to-text
