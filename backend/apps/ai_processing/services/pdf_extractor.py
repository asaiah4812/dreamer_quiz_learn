import fitz  # PyMuPDF
import io
import logging
from typing import Union

logger = logging.getLogger(__name__)

class DocumentTextExtractor:
    def __init__(self, file_input: Union[str, bytes], filename: str = ''):
        """
        Accepts either a local file path (str) or binary document stream (bytes).
        Supports PDF (.pdf) and Word (.docx, .doc) documents.
        Compatible with both Local Storage and Cloud Storage (Cloudinary, S3).
        """
        self.file_input = file_input
        self.filename = filename.lower()

    def extract_text_and_metadata(self) -> dict:
        """
        Extracts raw text, page count, and determines if OCR is necessary.
        Returns dict:
          - 'extracted_text': str
          - 'page_count': int
          - 'is_ocr_applied': bool
        """
        if self.filename.endswith('.docx') or self.filename.endswith('.doc'):
            return self._extract_docx()

        # Try DOCX extraction if file bytes don't start with %PDF
        if isinstance(self.file_input, bytes) and not self.file_input.startswith(b'%PDF'):
            try:
                res = self._extract_docx()
                if res['extracted_text']:
                    return res
            except Exception:
                pass

        return self._extract_pdf()

    def _extract_docx(self) -> dict:
        """Extract text from Word (.docx) documents."""
        try:
            import docx
            if isinstance(self.file_input, bytes):
                doc = docx.Document(io.BytesIO(self.file_input))
            else:
                doc = docx.Document(self.file_input)

            full_text = [p.text for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_text:
                        full_text.append(" | ".join(row_text))

            text = "\n\n".join(full_text).strip()
            word_count = len(text.split())
            estimated_pages = max(1, word_count // 300)

            return {
                'extracted_text': text,
                'page_count': estimated_pages,
                'is_ocr_applied': False
            }
        except Exception as e:
            logger.warning(f"Word docx extraction failed: {e}")
            return self._extract_pdf()

    def _extract_pdf(self) -> dict:
        extracted_text = ""
        page_count = 0
        is_ocr_applied = False

        # Step 1: Attempt PyMuPDF text extraction
        try:
            if isinstance(self.file_input, bytes):
                doc = fitz.open(stream=self.file_input, filetype="pdf")
            else:
                doc = fitz.open(self.file_input)

            page_count = len(doc)
            pages_text = []

            for page in doc:
                text = page.get_text("text")
                pages_text.append(text)

            extracted_text = "\n\n".join(pages_text).strip()
            doc.close()
        except Exception as e:
            logger.warning(f"PyMuPDF extraction failed: {e}")

        # Step 2: Attempt pdfplumber fallback if PyMuPDF yielded very little text
        if len(extracted_text) < 100 and page_count > 0:
            try:
                import pdfplumber
                if isinstance(self.file_input, bytes):
                    with pdfplumber.open(io.BytesIO(self.file_input)) as pdf:
                        plumber_pages = [page.extract_text() or "" for page in pdf.pages]
                        extracted_text = "\n\n".join(plumber_pages).strip()
                else:
                    with pdfplumber.open(self.file_input) as pdf:
                        plumber_pages = [page.extract_text() or "" for page in pdf.pages]
                        extracted_text = "\n\n".join(plumber_pages).strip()
            except Exception as e:
                logger.warning(f"pdfplumber extraction failed: {e}")

        # Step 3: Check if PDF is scanned (low character count relative to page count)
        avg_chars_per_page = len(extracted_text) / max(page_count, 1)
        if avg_chars_per_page < 50:
            logger.info(f"Low text density detected ({avg_chars_per_page:.1f} chars/page). Invoking Tesseract OCR...")
            ocr_text = self._perform_ocr()
            if len(ocr_text) > len(extracted_text):
                extracted_text = ocr_text
                is_ocr_applied = True

        return {
            'extracted_text': extracted_text,
            'page_count': page_count,
            'is_ocr_applied': is_ocr_applied,
        }

    def _perform_ocr(self) -> str:
        """
        Performs OCR on scanned PDFs using pdf2image and pytesseract.
        """
        try:
            import pytesseract
            from pdf2image import convert_from_bytes, convert_from_path

            if isinstance(self.file_input, bytes):
                images = convert_from_bytes(self.file_input)
            else:
                images = convert_from_path(self.file_input)

            ocr_pages = []
            for img in images:
                text = pytesseract.image_to_string(img)
                ocr_pages.append(text)
            return "\n\n".join(ocr_pages).strip()
        except Exception as e:
            logger.warning(f"OCR processing failed or skipped: {e}")
            return ""

    @staticmethod
    def chunk_text(text: str, chunk_size_words: int = 2000) -> list[str]:
        """
        Splits text into manageable chunks for LLM processing.
        """
        words = text.split()
        if not words:
            return []

        chunks = []
        for i in range(0, len(words), chunk_size_words):
            chunk = " ".join(words[i:i + chunk_size_words])
            chunks.append(chunk)

        return chunks

# Alias for backward compatibility
PDFExtractor = DocumentTextExtractor
