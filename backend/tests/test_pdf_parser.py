from pathlib import Path

from backend.app.parsers.pdf_parser import PDFParserService


def test_bad_pdf_requires_ocr(tmp_path):
    path = tmp_path / "bad.pdf"
    path.write_bytes(b"not a real pdf")

    result = PDFParserService(min_text_length=20).parse(path)

    assert result.parse_status == "requires_ocr"
    assert result.extracted_fields == {}
    assert result.warnings
