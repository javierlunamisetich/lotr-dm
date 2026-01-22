import unittest
from unittest.mock import MagicMock, patch
from src.pdf_loader import extract_text_from_pdf, load_pdfs

class TestPDFLoader(unittest.TestCase):
    @patch('src.pdf_loader.pypdf.PdfReader')
    @patch('src.pdf_loader.os.path.exists')
    def test_extract_text_from_pdf(self, mock_exists, mock_pdf_reader):
        # Setup mock
        mock_exists.return_value = True
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Page 1 Content"
        mock_pdf_reader.return_value.pages = [mock_page]

        # Execute
        text = extract_text_from_pdf("dummy.pdf")

        # Verify
        self.assertEqual(text, "Page 1 Content")
        mock_pdf_reader.assert_called_with("dummy.pdf")

    @patch('src.pdf_loader.extract_text_from_pdf')
    def test_load_pdfs(self, mock_extract):
        # Setup mock
        mock_extract.side_effect = ["Content A", "Content B"]

        # Execute
        combined_text = load_pdfs(["/path/to/a.pdf", "/path/to/b.pdf"])

        # Verify
        self.assertIn("--- START OF FILE: a.pdf ---", combined_text)
        self.assertIn("Content A", combined_text)
        self.assertIn("--- START OF FILE: b.pdf ---", combined_text)
        self.assertIn("Content B", combined_text)

if __name__ == '__main__':
    unittest.main()
