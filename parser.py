import io
import docx
from pypdf import PdfReader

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

def extract_resume_text(uploaded_file) -> str:
    """
    General entrypoint to extract text based on the file type.
    Accepts a Streamlit UploadedFile object.
    """
    if uploaded_file is None:
        return ""
        
    file_name = uploaded_file.name.lower()
    
    # Wrap in BytesIO if it is not already
    file_bytes = uploaded_file.getvalue()
    stream = io.BytesIO(file_bytes)
    
    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(stream)
    elif file_name.endswith(".docx"):
        return extract_text_from_docx(stream)
    elif file_name.endswith(".txt"):
        return extract_text_from_txt(stream)
    else:
        # Try as plain text if format unknown
        return extract_text_from_txt(stream)
