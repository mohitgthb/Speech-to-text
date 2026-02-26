"""
pdf_generator.py  –  Export study notes to a downloadable PDF
=============================================================
Uses fpdf2 (a pure-Python PDF library) to convert the Markdown-ish
notes string into a nicely formatted PDF document.

We do lightweight Markdown parsing (headings, bullets) – not a full
Markdown renderer – which is more than enough for this project.
"""

import re
import tempfile
from fpdf import FPDF


class NotesPDF(FPDF):
    """Custom PDF class with header / footer branding."""

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, "Lecture Voice-to-Notes Generator", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")


def _sanitize(text: str) -> str:
    """Remove characters that fpdf2's Latin-1 font can't render."""
    # Replace common Unicode with ASCII approximations.
    replacements = {
        "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"', "\u2026": "...", "\u2022": "-",
        "\u25cf": "-", "\u2610": "[ ]", "\u2611": "[x]",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    # Drop anything still outside Latin-1.
    return text.encode("latin-1", errors="replace").decode("latin-1")


def generate_pdf(notes_markdown: str, transcript: str = "") -> bytes:
    """Convert notes Markdown and optional transcript into a PDF.

    Parameters
    ----------
    notes_markdown : str
        The Gemini-generated study notes in Markdown format.
    transcript : str, optional
        The raw transcript to include at the end of the PDF.

    Returns
    -------
    bytes
        The PDF file content as bytes (ready for st.download_button).
    """
    pdf = NotesPDF()
    pdf.alias_nb_pages()        # Enable {nb} placeholder in footer.
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # ── Render study notes ──────────────────────────────────
    _render_markdown(pdf, notes_markdown)

    # ── Optionally append transcript ────────────────────────
    if transcript:
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(0, 10, "Full Transcript", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(60, 60, 60)
        pdf.multi_cell(0, 6, _sanitize(transcript))

    # ── Write to bytes ──────────────────────────────────────
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(tmp.name)
    tmp.close()
    with open(tmp.name, "rb") as f:
        return f.read()


# ──────────────────────────────────────────────
#  Lightweight Markdown → PDF renderer
# ──────────────────────────────────────────────
def _render_markdown(pdf: FPDF, md: str):
    """Parse simple Markdown (headings, bold, bullets) into PDF cells."""
    lines = md.split("\n")
    for line in lines:
        stripped = line.strip()
        if not stripped:
            pdf.ln(3)
            continue

        # ── Heading level detection ──
        if stripped.startswith("### "):
            pdf.set_font("Helvetica", "B", 13)
            pdf.set_text_color(50, 50, 50)
            pdf.cell(0, 8, _sanitize(stripped[4:]), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
        elif stripped.startswith("## "):
            pdf.set_font("Helvetica", "B", 15)
            pdf.set_text_color(40, 40, 40)
            pdf.cell(0, 9, _sanitize(stripped[3:]), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(3)
        elif stripped.startswith("# "):
            pdf.set_font("Helvetica", "B", 17)
            pdf.set_text_color(30, 30, 30)
            pdf.cell(0, 10, _sanitize(stripped[2:]), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(4)

        # ── Bullet points ──
        elif stripped.startswith("- ") or stripped.startswith("* "):
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(60, 60, 60)
            # Indent bullet text slightly.
            pdf.cell(6)  # left margin for bullet
            pdf.cell(4, 6, chr(8226))  # bullet character
            # Handle bold fragments inside bullets.
            _write_with_bold(pdf, stripped[2:])
            pdf.ln(6)

        # ── Regular text ──
        else:
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(60, 60, 60)
            _write_with_bold(pdf, stripped)
            pdf.ln(6)


def _write_with_bold(pdf: FPDF, text: str):
    """Write text, toggling bold for fragments wrapped in **...**."""
    # Split on **…** patterns.
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            pdf.set_font("Helvetica", "B", 10)
            pdf.write(6, _sanitize(part[2:-2]))
            pdf.set_font("Helvetica", "", 10)
        else:
            pdf.write(6, _sanitize(part))
