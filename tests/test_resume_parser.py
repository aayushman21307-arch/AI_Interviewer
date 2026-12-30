import pytest

from modules.resume_parser import ResumeParser


def test_rejects_non_pdf():
    parser = ResumeParser(5 * 1024 * 1024)
    with pytest.raises(ValueError, match="Unsupported"):
        parser.validate("resume.txt", b"plain text")


def test_rejects_empty_pdf():
    parser = ResumeParser(5 * 1024 * 1024)
    with pytest.raises(ValueError, match="empty"):
        parser.validate("resume.pdf", b"")


def test_rejects_file_over_limit():
    parser = ResumeParser(10)
    with pytest.raises(ValueError, match="too large"):
        parser.validate("resume.pdf", b"%PDF-" + b"x" * 20)
