"""CPU-bound resume text extraction service.

Extracts plain text from PDF, DOCX, and TXT files using only CPU-bound
libraries (pypdf, python-docx).  NO Gemini / LLM calls are made here.

The synchronous extraction functions are deliberately run inside a thread
pool via ``asyncio.run_in_executor`` so the FastAPI event loop stays
responsive while heavy PDF parsing runs on a worker thread.
"""

from __future__ import annotations

import asyncio
import io
import re
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor

import docx
from pypdf import PdfReader

from backend.models import ExtractionResponse
from core.logger import get_logger

logger = get_logger(__name__)

# A dedicated thread pool for CPU-bound extraction work.
# max_workers=None lets Python pick a sensible default (usually min(32, os.cpu_count()+4)).
_extraction_pool = ThreadPoolExecutor(max_workers=None)


# ---------------------------------------------------------------------------
# Synchronous extraction functions (CPU-bound)
# ---------------------------------------------------------------------------

def extract_text_from_pdf(file_stream: io.BytesIO) -> str:
    """Extract text from an in-memory PDF file stream."""
    try:
        reader = PdfReader(file_stream)
        text_parts: list[str] = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return "\n".join(text_parts)
    except Exception as e:
        raise ValueError(f"Error parsing PDF: {str(e)}")


def extract_text_from_docx(file_stream: io.BytesIO) -> str:
    """Extract text from an in-memory DOCX file stream."""
    try:
        doc = docx.Document(file_stream)
        text_parts: list[str] = []
        for para in doc.paragraphs:
            if para.text:
                text_parts.append(para.text)

        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text:
                        text_parts.append(cell.text)

        return "\n".join(text_parts)
    except Exception as e:
        raise ValueError(f"Error parsing DOCX: {str(e)}")


def extract_text_from_txt(file_stream: io.BytesIO) -> str:
    """Extract text from an in-memory text file stream."""
    try:
        content = file_stream.read()
        if isinstance(content, bytes):
            try:
                return content.decode("utf-8")
            except UnicodeDecodeError:
                return content.decode("latin-1")
        return str(content)
    except Exception as e:
        raise ValueError(f"Error parsing text file: {str(e)}")


# ---------------------------------------------------------------------------
# CPU-based text normalisation (replaces the old LLM normalisation)
# ---------------------------------------------------------------------------

# Pattern for page headers / footers like "Page 1 of 3", "- 2 -", etc.
_PAGE_PATTERN = re.compile(
    r"^[\s\-]*(?:page\s+)?\d+\s*(?:of\s+\d+)?[\s\-]*$",
    re.IGNORECASE,
)

# Non-standard bullet characters to strip
_BULLET_CHARS = re.compile(r"[•●◦▪▸►➢➤➜⬥🞉⏵⁃‣∙◆◇○■□★☆✦✧→›»]")

# Excessive whitespace (3+ newlines → 2)
_EXCESS_NEWLINES = re.compile(r"\n{3,}")

# Excessive spaces within a line (2+ spaces → 1)
_EXCESS_SPACES = re.compile(r"[^\S\n]{2,}")


def normalize_text_cpu(raw_text: str) -> str:
    """Clean up raw extracted text using only CPU-based operations.

    This replaces the old LLM-based normalisation and performs:
    1. Unicode NFKC normalisation (e.g. ﬁ → fi)
    2. Removal of non-standard bullet characters
    3. Stripping of page header / footer lines
    4. Collapse of excessive blank lines and spaces
    5. Final strip of leading / trailing whitespace
    """
    if not raw_text or len(raw_text.strip()) < 10:
        return raw_text

    # 1. Unicode normalisation
    text = unicodedata.normalize("NFKC", raw_text)

    # 2. Replace non-standard bullet chars with a dash
    text = _BULLET_CHARS.sub("- ", text)

    # 3. Strip page header/footer lines
    lines = text.split("\n")
    cleaned_lines: list[str] = []
    for line in lines:
        stripped = line.strip()
        if _PAGE_PATTERN.match(stripped):
            continue
        cleaned_lines.append(line)
    text = "\n".join(cleaned_lines)

    # 4. Collapse excessive whitespace
    text = _EXCESS_NEWLINES.sub("\n\n", text)
    text = _EXCESS_SPACES.sub(" ", text)

    # 5. Final strip
    text = text.strip()

    return text


# ---------------------------------------------------------------------------
# Synchronous pipeline (runs inside thread pool)
# ---------------------------------------------------------------------------

def _extract_and_normalise(file_bytes: bytes, file_name: str) -> tuple[str, float]:
    """Synchronous extraction + CPU normalisation.

    Returns ``(normalised_text, elapsed_seconds)``.
    This function is designed to run inside a thread pool executor.
    """
    t0 = time.perf_counter()

    file_name_lower = file_name.lower()
    file_size_kb = len(file_bytes) / 1024
    logger.info(f"Extraction started: {file_name} ({file_size_kb:.1f} KB)")

    stream = io.BytesIO(file_bytes)

    if file_name_lower.endswith(".pdf"):
        raw_text = extract_text_from_pdf(stream)
    elif file_name_lower.endswith(".docx"):
        raw_text = extract_text_from_docx(stream)
    elif file_name_lower.endswith(".txt"):
        raw_text = extract_text_from_txt(stream)
    else:
        logger.warning(
            f"Unknown extension for {file_name}. Attempting plain-text extraction."
        )
        raw_text = extract_text_from_txt(stream)

    normalised = normalize_text_cpu(raw_text)
    elapsed = time.perf_counter() - t0
    logger.info(
        f"Extraction finished: {file_name} — {len(normalised)} chars in {elapsed:.3f}s"
    )
    return normalised, elapsed


# ---------------------------------------------------------------------------
# Async entry point (called by FastAPI routes)
# ---------------------------------------------------------------------------

async def extract_resume_text_async(
    file_bytes: bytes,
    file_name: str,
) -> ExtractionResponse:
    """Extract and normalise resume text, running the CPU work in a thread pool.

    Parameters
    ----------
    file_bytes:
        Raw bytes of the uploaded file.
    file_name:
        Original file name (used to detect format by extension).

    Returns
    -------
    ExtractionResponse
        Pydantic model with the cleaned text and timing metadata.
    """
    loop = asyncio.get_running_loop()

    # Offload CPU-bound parsing + normalisation to the thread pool
    text, elapsed = await loop.run_in_executor(
        _extraction_pool,
        _extract_and_normalise,
        file_bytes,
        file_name,
    )

    return ExtractionResponse(
        file_name=file_name,
        resume_text=text,
        char_count=len(text),
        extraction_time_seconds=round(elapsed, 4),
    )
