from typing import Any


def evidence_item(text: str) -> str:
    return text


def low_data_warning(features: dict[str, Any]) -> str | None:
    non_empty = sum(1 for value in features.values() if value not in (None, "", [], {}))
    if non_empty < 7:
        return "Данных формально достаточно, но признаков мало; результат требует особенно внимательной проверки."
    return None
