from typing import Any

from backend.app.core.config import get_settings
from backend.app.ml.feature_requirements import FEATURE_REQUIREMENTS


def _value_is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, set, dict)):
        return len(value) == 0
    return False


def _plain_value(value: Any) -> Any:
    if isinstance(value, dict) and "value" in value:
        return value.get("value")
    return value


def _confidence(value: Any) -> float | None:
    if isinstance(value, dict) and "confidence" in value:
        try:
            return float(value["confidence"])
        except (TypeError, ValueError):
            return None
    return None


def validate_ml_features(data: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    extracted_fields: dict[str, Any] = {}
    missing_required_fields: list[str] = []
    low_confidence_fields: list[str] = []
    warnings: list[str] = []

    for requirement in FEATURE_REQUIREMENTS:
        raw_value = data.get(requirement.name)
        value = _plain_value(raw_value)
        if _value_is_empty(value):
            if requirement.required:
                missing_required_fields.append(requirement.name)
            continue

        extracted_fields[requirement.name] = value
        confidence = _confidence(raw_value)
        if confidence is not None and confidence < settings.low_confidence_threshold:
            low_confidence_fields.append(requirement.name)
            warnings.append(f"Поле '{requirement.title_ru}' распознано с низкой уверенностью.")

    return {
        "is_complete": len(missing_required_fields) == 0,
        "missing_required_fields": missing_required_fields,
        "low_confidence_fields": low_confidence_fields,
        "extracted_fields": extracted_fields,
        "warnings": warnings,
    }
