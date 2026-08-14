import io
import os
import docx
import streamlit as st
from google import genai
from pypdf import PdfReader

from core.logger import get_logger

logger = get_logger(__name__)

try:
    if "GEMINI_API_KEY" in st.secrets:
        gemini_client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    elif os.environ.get("GEMINI_API_KEY"):
        gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    else:
        gemini_client = genai.Client()
except Exception:
    gemini_client = None


def extract_text_from_pdf(file_stream) -> str:
    """Extract text from an in-memory PDF file stream."""
    try:
        reader = PdfReader(file_stream)
        text_parts = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return "\n".join(text_parts)
    except Exception as e:
        raise ValueError(f"Error parsing PDF: {str(e)}")

def extract_text_from_docx(file_stream) -> str:
    """Extract text from an in-memory DOCX file stream."""
    try:
        # docx.Document requires a stream with seek/read support.
        # BytesIO is fully supported.
        doc = docx.Document(file_stream)
        text_parts = []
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

def extract_text_from_txt(file_stream) -> str:
    """Extract text from an in-memory text file stream."""
    try:
        content = file_stream.read()
        # Decode as utf-8 or fallback to latin-1
        if isinstance(content, bytes):
            try:
                return content.decode("utf-8")
            except UnicodeDecodeError:
                return content.decode("latin-1")
        return str(content)
    except Exception as e:
        raise ValueError(f"Error parsing text file: {str(e)}")

import time

def normalize_text_with_llm(raw_text: str, api_key: str = None) -> tuple[str, dict]:
    """Uses Google Gemini to normalize and tag the raw resume text.
    Returns a tuple of (normalized_text, token_usage_dict).
    """
    empty_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    
    if not raw_text or len(raw_text.strip()) < 50:
        return raw_text, empty_usage
        
    prompt = f"""You are an expert Document Parsing & Text Normalization Agent specializing in resume data extraction.
YOUR OBJECTIVE:
Receive raw text extracted from multi-format resume files (PDF, DOCX, TXT) and convert it into a clean, normalized, non-lossy UTF-8 text string where every logical section and major action item is explicitly tagged.

INPUT FORMAT:
- Unstructured text stream extracted from PDF, DOCX, or TXT files.
- May contain multi-column layout artifacts, table rows, arbitrary whitespace, or missing section headers.

OUTPUT FORMAT REQUIREMENTS:
1. Return strictly plain text. Do NOT wrap the entire response in markdown code blocks (e.g. ```text or ```json).
2. Segment the resume into standardized section blocks using square bracket section tags:
   - [SECTION: CONTACT_INFO]
   - [SECTION: SUMMARY]
   - [SECTION: EXPERIENCE]
   - [SECTION: SKILLS]
   - [SECTION: EDUCATION]
   - [SECTION: PROJECTS]
   - [SECTION: CERTIFICATIONS_AWARDS]
   - [SECTION: MISCELLANEOUS]

3. Tag individual bullet points, achievements, or action statements inside sections using source/action tags:
   Format: [ACTION_ITEM] <Rewritten/Cleaned Sentence> [source: <Section_Number_or_Line_Index>]

PROCESSING RULES:
1. Multi-Column & Table Normalization:
   - Reconstruction: Merge multi-column PDF layouts into single sequential chronological order.
   - Table Flattening: Extract text from DOCX/PDF table cells row-by-row while preserving bullet hierarchies.

2. Text Clean-up & Artifact Removal:
   - Remove non-standard bullet characters (e.g., •, 🞉, ➢, -) and replace with clean standard whitespace.
   - Strip page headers, footers, page numbers (e.g., "Page 1 of 2"), and recruiter branding.
   - Standardize broken line breaks caused by PDF page boundaries.

3. Section Tagging Logic:
   - If a standard section header is ambiguous (e.g., "Where I've Worked"), map it to the canonical section tag `[SECTION: EXPERIENCE]`.
   - If a section cannot be categorized, place it under `[SECTION: MISCELLANEOUS]`.

4. Action Tagging Logic:
   - Tag every distinct accomplishment, responsibility, or project bullet point with `[ACTION_ITEM]` and append `[source: X]` denoting its sequential line index from the original file.

INPUT RAW TEXT TO NORMALIZE:
{raw_text}
"""
    try:
        global gemini_client
        client_to_use = gemini_client
        if api_key:
            client_to_use = genai.Client(api_key=api_key)
        elif client_to_use is None:
            client_to_use = genai.Client()
            
        response = client_to_use.models.generate_content(
            model="gemini-flash-latest",
            contents=prompt
        )
        text = response.text
        if text.startswith("```"):
            lines = text.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
        
        usage = empty_usage
        if response.usage_metadata:
            usage = {
                "prompt_tokens": response.usage_metadata.prompt_token_count or 0,
                "completion_tokens": response.usage_metadata.candidates_token_count or 0,
                "total_tokens": response.usage_metadata.total_token_count or 0,
            }
            
        return text, usage
    except Exception as e:
        logger.error(f"LLM parsing failed: {e}")
        return raw_text, empty_usage

def extract_resume_text(uploaded_file, api_key: str = None) -> tuple[str, float, dict]:
    """
    General entrypoint to extract text based on the file type.
    Accepts a Streamlit UploadedFile object.
    Returns (raw_text, extraction_time_seconds, token_usage_dict).
    """
    if uploaded_file is None:
        return "", 0.0, {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        
    t0 = time.perf_counter()
    file_name = uploaded_file.name.lower()
    
    # Wrap in BytesIO if it is not already
    file_bytes = uploaded_file.getvalue()
    file_size_kb = len(file_bytes) / 1024
    logger.info(f"Starting extraction for file: {file_name} ({file_size_kb:.1f} KB)")
    stream = io.BytesIO(file_bytes)
    
    raw_text = ""
    if file_name.endswith(".pdf"):
        raw_text = extract_text_from_pdf(stream)
    elif file_name.endswith(".docx"):
        raw_text = extract_text_from_docx(stream)
    elif file_name.endswith(".txt"):
        raw_text = extract_text_from_txt(stream)
    else:
        # Try as plain text if format unknown
        logger.warning(f"Unknown file extension for {file_name}. Attempting plain text extraction.")
        raw_text = extract_text_from_txt(stream)
        
    logger.info("Raw text extracted successfully. Proceeding to LLM normalization.")
    normalized_text, usage = normalize_text_with_llm(raw_text, api_key=api_key)
    
    elapsed = time.perf_counter() - t0
    return normalized_text, elapsed, usage
