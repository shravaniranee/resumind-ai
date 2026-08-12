import os
import pytest
from unittest.mock import patch, MagicMock

from services.extraction import parser

# Resolve the sample resume relative to this test file so it works
# regardless of the directory pytest is invoked from.
FIXTURE_PDF = os.path.join(
    os.path.dirname(__file__), "..", "fixtures", "john_doe_resume.pdf"
)


class DummyUploadedFile:
    def __init__(self, path, name):
        self.path = path
        self.name = name

    def getvalue(self):
        with open(self.path, "rb") as f:
            return f.read()


def test_extract_resume_text_pdf():
    if not os.path.exists(FIXTURE_PDF):
        pytest.skip(f"Test file {FIXTURE_PDF} not found")

    f = DummyUploadedFile(FIXTURE_PDF, "john_doe_resume.pdf")

    # Mock the LLM response to avoid requiring a real API key during tests.
    with patch("services.extraction.parser.genai.Client") as MockClient:
        mock_instance = MockClient.return_value
        mock_response = MagicMock()
        mock_response.text = "[SECTION: EXPERIENCE]\n[ACTION_ITEM] Built a parser [source: 1]"
        mock_instance.models.generate_content.return_value = mock_response

        # Also override the module-level client in case it was initialised at import.
        with patch("services.extraction.parser.gemini_client", mock_instance):
            result = parser.extract_resume_text(f)

            assert "[SECTION: EXPERIENCE]" in result
            assert "[ACTION_ITEM]" in result


def test_extract_resume_text_fallback():
    # When the LLM call fails, we should fall back to the raw extracted text.
    if not os.path.exists(FIXTURE_PDF):
        pytest.skip(f"Test file {FIXTURE_PDF} not found")

    f = DummyUploadedFile(FIXTURE_PDF, "john_doe_resume.pdf")

    with patch("services.extraction.parser.genai.Client") as MockClient:
        mock_instance = MockClient.return_value
        mock_instance.models.generate_content.side_effect = Exception("API Error")

        with patch("services.extraction.parser.gemini_client", mock_instance):
            result = parser.extract_resume_text(f)

            # The fallback returns raw PDF text, which includes the candidate name.
            assert "John Doe" in result
            assert "MORGAN STANLEY" in result
