
import pytest
from research import document_processor


# 1. Text Chunking Tests

def test_chunk_text_with_overlap():
    result = document_processor.chunk_text(
        "ResearchMind testing",
        chunk_size=10,
        overlap=2
    )

    assert result == ["ResearchMi", "Mind testi", "ting"]


def test_chunk_text_without_overlap():
    result = document_processor.chunk_text(
        "ABCDEFGHIJ",
        chunk_size=5,
        overlap=0
    )

    assert result == ["ABCDE", "FGHIJ"]


def test_chunk_text_with_empty_text():
    assert document_processor.chunk_text("") == []


def test_chunk_text_smaller_than_chunk_size():
    result = document_processor.chunk_text(
        "Hello",
        chunk_size=10,
        overlap=2
    )

    assert result == ["Hello"]


def test_chunk_text_rejects_zero_chunk_size():
    with pytest.raises(ValueError):
        document_processor.chunk_text("Hello", chunk_size=0)


def test_chunk_text_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        document_processor.chunk_text(
            "Hello World",
            chunk_size=5,
            overlap=5
        )


# 2. PDF Extraction Tests

def test_extract_pdf_text(monkeypatch):
    class FakePage:
        def __init__(self, text):
            self.text = text

        def extract_text(self):
            return self.text

    class FakePdfReader:
        def __init__(self, file_path):
            self.pages = [
                FakePage("First page content"),
                FakePage(None),
                FakePage("Second page content")
            ]

    monkeypatch.setattr(
        document_processor,
        "PdfReader",
        FakePdfReader
    )

    result = document_processor.extract_pdf_text("dummy.pdf")

    assert result == "First page content\nSecond page content"


def test_extract_pdf_text_with_no_readable_text(monkeypatch):
    class FakePage:
        def extract_text(self):
            return None

    class FakePdfReader:
        def __init__(self, file_path):
            self.pages = [FakePage()]

    monkeypatch.setattr(
        document_processor,
        "PdfReader",
        FakePdfReader
    )

    assert document_processor.extract_pdf_text("dummy.pdf") == ""
