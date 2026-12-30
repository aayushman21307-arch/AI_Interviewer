import re
from io import BytesIO
from typing import Optional

from pypdf import PdfReader


class ResumeParser:
    def __init__(self, max_bytes: int):
        self.max_bytes = max_bytes

    def validate(self, file_name: str, content: bytes) -> None:
        if not file_name.lower().endswith(".pdf"):
            raise ValueError("Unsupported file type. Please upload a PDF resume.")
        if not content:
            raise ValueError("The uploaded PDF is empty.")
        if len(content) > self.max_bytes:
            mb = self.max_bytes / (1024 * 1024)
            raise ValueError(f"The resume is too large. The maximum size is {mb:g} MB.")
        if not content.startswith(b"%PDF"):
            raise ValueError("The file is not a readable PDF.")

    @staticmethod
    def clean(text: str) -> str:
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def parse(self, file_name: str, content: bytes) -> str:
        self.validate(file_name, content)
        try:
            reader = PdfReader(BytesIO(content))
            pages = [page.extract_text() or "" for page in reader.pages]
        except Exception as exc:
            raise ValueError("The PDF is corrupt or unreadable. Please upload another PDF.") from exc
        text = self.clean("\n".join(pages))
        if len(text) < 40:
            raise ValueError(
                "Little or no text could be extracted. This PDF may be scanned; "
                "please upload a text-based PDF."
            )
        return text[:30000]
