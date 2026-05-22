from pathlib import Path
from typing import Any

import pandas as pd


CSV_COLUMN_MAPPING = {
    "full_name": "full_name",
    "фио": "full_name",
    "patient_name": "full_name",
    "birth_date": "birth_date",
    "дата_рождения": "birth_date",
    "age": "age",
    "возраст": "age",
    "sex": "sex",
    "пол": "sex",
    "snils": "snils",
    "снилс": "snils",
    "profession": "profession",
    "профессия": "profession",
    "должность": "profession",
    "organization": "organization",
    "организация": "organization",
    "department": "department",
    "подразделение": "department",
    "work_experience_years": "work_experience_years",
    "стаж": "work_experience_years",
    "harmful_factors": "harmful_factors",
    "assigned_harmful_factors": "harmful_factors",
    "вредные_факторы": "harmful_factors",
    "blood_pressure_systolic": "blood_pressure_systolic",
    "blood_pressure_diastolic": "blood_pressure_diastolic",
    "glucose": "glucose",
    "cholesterol": "cholesterol",
    "hearing_loss": "hearing_loss",
    "vision_status": "vision_status",
    "neurologist_conclusion": "neurologist_conclusion",
    "psychiatrist_conclusion": "psychiatrist_conclusion",
    "narcologist_conclusion": "narcologist_conclusion",
    "lab_abnormalities": "lab_abnormalities",
    "diagnosis_codes": "diagnosis_codes",
}

LIST_FIELDS = {"harmful_factors", "lab_abnormalities", "diagnosis_codes"}


def _normalize_column(column: str) -> str:
    return column.strip().lower().replace(" ", "_")


def _clean_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, str):
        return value.strip()
    return value


def _list_value(value: Any) -> list[str]:
    value = _clean_value(value)
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return value
    return [part.strip() for part in str(value).replace(",", ";").split(";") if part.strip()]


def parse_csv_file(path: Path) -> dict[str, Any]:
    df = pd.read_csv(path)
    records: list[dict[str, Any]] = []
    warnings: list[str] = []

    for _, row in df.iterrows():
        mapped: dict[str, Any] = {}
        raw: dict[str, Any] = {}
        unknown: dict[str, Any] = {}
        for column in df.columns:
            normalized = _normalize_column(column)
            value = _clean_value(row[column])
            raw[column] = value
            target = CSV_COLUMN_MAPPING.get(normalized)
            if target is None:
                unknown[column] = value
                continue
            mapped[target] = _list_value(value) if target in LIST_FIELDS else value
        records.append({"fields": mapped, "raw": raw, "unknown_columns": unknown})

    if len(df) == 0:
        warnings.append("CSV не содержит строк с пациентами.")
    if len(df) > 1:
        warnings.append(f"CSV содержит {len(df)} строк; для каждой строки будет создан отдельный пациент.")

    return {
        "records": records,
        "row_count": int(len(df)),
        "columns": list(df.columns),
        "warnings": warnings,
    }
