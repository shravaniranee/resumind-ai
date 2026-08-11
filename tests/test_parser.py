import pytest
import os
import parser
from unittest.mock import patch, MagicMock

class DummyUploadedFile:
    def __init__(self, path, name):
        self.path = path
        self.name = name
    def getvalue(self):
        with open(self.path, "rb") as f:
            return f.read()

def test_extract_resume_text_pdf():
    # Setup test file
    pdf_path = "john_doe_resume.pdf"
    if not os.path.exists(pdf_path):
        pytest.skip(f"Test file {pdf_path} not found")
        
    f = DummyUploadedFile(pdf_path, "john_doe_resume.pdf")
    
    # We mock the LLM response to avoid requiring a real API key during tests
    with patch('parser.genai.Client') as MockClient:
        mock_instance = MockClient.return_value
        mock_response = MagicMock()
        mock_response.text = "[SECTION: EXPERIENCE]\n[ACTION_ITEM] Built a parser [source: 1]"
        mock_instance.models.generate_content.return_value = mock_response
        
        # Or mock the global gemini_client if it was already initialized
        with patch('parser.gemini_client', mock_instance):
            result = parser.extract_resume_text(f)
            
            assert "[SECTION: EXPERIENCE]" in result
            assert "[ACTION_ITEM]" in result
            
def test_extract_resume_text_fallback():
    # Test that fallback to raw text works when LLM fails
    pdf_path = "john_doe_resume.pdf"
    if not os.path.exists(pdf_path):
        pytest.skip(f"Test file {pdf_path} not found")
        
    f = DummyUploadedFile(pdf_path, "john_doe_resume.pdf")
    
    # Mock the LLM client to raise an Exception
    with patch('parser.genai.Client') as MockClient:
        mock_instance = MockClient.return_value
        mock_instance.models.generate_content.side_effect = Exception("API Error")
        
        with patch('parser.gemini_client', mock_instance):
            result = parser.extract_resume_text(f)
            
            # The fallback should return the raw PDF text which includes the name
            assert "John Doe" in result
            assert "MORGAN STANLEY" in result
