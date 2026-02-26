"""
templates.py  –  Prompt templates sent to Google Gemini
=======================================================
Each function returns a ready-to-send prompt string.
Keeping prompts in a separate file makes them easy to tweak
without touching the rest of the code.
"""


def study_notes_prompt(transcript: str) -> str:
    """Prompt that asks Gemini to produce structured study notes,
    a key-concepts list, and 5 quiz questions from a lecture transcript.

    The response is expected in Markdown so Streamlit can render it nicely.
    """
    return f"""You are an expert academic assistant.

A student has recorded a lecture and transcribed it. Your job is to turn
the raw transcript into **high-quality study material**.

── TRANSCRIPT START ──
{transcript}
── TRANSCRIPT END ──

Please generate the following sections IN ORDER.  Use **Markdown** formatting.

### 1. Structured Study Notes
- Organize the lecture content under clear **headings** and **sub-headings**.
- Use **bullet points** for key information under each heading.
- Keep the language simple, clear, and student-friendly.
- Preserve important technical terms, definitions, and examples.

### 2. Key Concepts
- List the **top 5-10 most important concepts** mentioned in the lecture.
- For each concept, write a one-sentence explanation.

### 3. Quiz Questions
- Generate exactly **5 multiple-choice questions** (A / B / C / D) that test
  understanding of the lecture content.
- After each question, indicate the **correct answer** and a brief explanation.

Important rules:
- Do NOT invent information that is not in the transcript.
- If the transcript is too short or unclear, do your best and note any gaps.
- Output ONLY the Markdown content — no extra commentary.
"""


def summary_only_prompt(transcript: str) -> str:
    """A shorter prompt that generates just a summary (optional enhancement)."""
    return f"""Summarize the following lecture transcript in 5-8 bullet points.
Keep it concise and student-friendly.

{transcript}
"""
