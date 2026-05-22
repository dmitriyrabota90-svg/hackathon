import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class PDFParseResult:
    raw_text: str
    extracted_fields: dict[str, Any]
    low_confidence_fields: list[str]
    warnings: list[str]
    parse_status: str


class OCRService:
    def extract_text(self, path: Path) -> str:
        # OCR is intentionally not implemented in the MVP.
        return ""


class PDFParserService:
    def __init__(self, ocr_service: OCRService | None = None, min_text_length: int = 80):
        self.ocr_service = ocr_service or OCRService()
        self.min_text_length = min_text_length

    def parse(self, path: Path) -> PDFParseResult:
        text, warnings = self._extract_text_based_pdf(path)
        if len(text.strip()) < self.min_text_length:
            return PDFParseResult(
                raw_text=text,
                extracted_fields={},
                low_confidence_fields=[],
                warnings=warnings + ["Текстовый слой PDF не найден или слишком короткий. Требуется OCR."],
                parse_status="requires_ocr",
            )

        fields, low_confidence = self._extract_basic_fields(text)
        status = "parsed" if fields and not low_confidence else "parsed_with_warnings"
        if not fields:
            status = "requires_manual_input"
        return PDFParseResult(
            raw_text=text,
            extracted_fields=fields,
            low_confidence_fields=low_confidence,
            warnings=warnings,
            parse_status=status,
        )

    def _extract_text_based_pdf(self, path: Path) -> tuple[str, list[str]]:
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(path))
            parts = [(page.extract_text() or "") for page in reader.pages]
            return "\n".join(parts).strip(), []
        except Exception as exc:
            return "", [f"Не удалось извлечь текст из PDF: {exc}"]

    def _extract_basic_fields(self, text: str) -> tuple[dict[str, Any], list[str]]:
        fields: dict[str, Any] = {}
        low_confidence: list[str] = []

        age_match = re.search(r"(?:возраст|age)\D{0,10}(\d{2})", text, flags=re.IGNORECASE)
        if age_match:
            fields["age"] = int(age_match.group(1))

        profession_match = re.search(r"(?:профессия|должность|profession)\s*[:\-]\s*([^\n\r;]+)", text, flags=re.IGNORECASE)
        if profession_match:
            fields["profession"] = profession_match.group(1).strip()

        factors_match = re.search(r"(?:вредные факторы|harmful factors)\s*[:\-]\s*([^\n\r]+)", text, flags=re.IGNORECASE)
        if factors_match:
            factors = [part.strip() for part in re.split(r"[;,]", factors_match.group(1)) if part.strip()]
            fields["harmful_factors"] = factors

        if "лор" in text.lower() or "отоларинголог" in text.lower():
            fields["hearing_loss"] = {"value": "снижение слуха" in text.lower(), "confidence": 0.65}
            low_confidence.append("hearing_loss")

        return fields, low_confidence
