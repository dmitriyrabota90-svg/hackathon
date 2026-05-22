from typing import Any

from backend.app.ml.explainability import evidence_item, low_data_warning


MODEL_VERSION = "dummy-profpat-v0.1"


def _as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    return str(value).strip().lower() in {"1", "true", "yes", "да", "истина", "есть", "выявлено"}


def _contains(values: Any, needle: str) -> bool:
    if values is None:
        return False
    if isinstance(values, list):
        text = " ".join(str(item).lower() for item in values)
    else:
        text = str(values).lower()
    return needle.lower() in text


def _number(value: Any) -> float | None:
    try:
        if value in (None, ""):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _article(code: str, title: str, probability: float, evidence: list[str]) -> dict[str, Any]:
    if probability >= 0.8:
        confidence = "high"
    elif probability >= 0.55:
        confidence = "medium"
    else:
        confidence = "low"
    return {
        "article_code": code,
        "article_title": title,
        "probability": probability,
        "confidence": confidence,
        "evidence": evidence,
    }


def predict_articles(features: dict[str, Any]) -> dict[str, Any]:
    factors = features.get("harmful_factors") or []
    warnings = ["ML-модель предлагает варианты; финальное решение принимает профпатолог."]
    low_data = low_data_warning(features)
    if low_data:
        warnings.append(low_data)

    articles: list[dict[str, Any]] = []
    experience = _number(features.get("work_experience_years")) or 0
    systolic = _number(features.get("blood_pressure_systolic"))
    diastolic = _number(features.get("blood_pressure_diastolic"))
    cholesterol = _number(features.get("cholesterol"))

    if _contains(factors, "шум") and _as_bool(features.get("hearing_loss")):
        evidence = [evidence_item("Вредный фактор: шум"), evidence_item("Есть снижение слуха")]
        probability = 0.87
        if experience >= 10:
            probability = 0.91
            evidence.append(evidence_item("Стаж работы более 10 лет"))
        articles.append(_article("IV.4", "Шум и снижение слуха", probability, evidence))

    if _contains(factors, "бензол") and features.get("lab_abnormalities"):
        articles.append(
            _article(
                "I.1.37.1",
                "Бензол и лабораторные отклонения",
                0.84,
                [evidence_item("Вредный фактор: бензол"), evidence_item("Есть лабораторные отклонения")],
            )
        )

    if (systolic and systolic >= 140 or diastolic and diastolic >= 90) and cholesterol and cholesterol >= 6.2:
        articles.append(
            _article(
                "CV.RISK",
                "Сердечно-сосудистый риск",
                0.68,
                [evidence_item("Повышенное артериальное давление"), evidence_item("Повышенный холестерин")],
            )
        )

    psych_text = " ".join(
        str(features.get(key) or "").lower()
        for key in ["psychiatrist_conclusion", "narcologist_conclusion"]
    )
    if any(token in psych_text for token in ["не пройден", "противопоказ", "наблюдение", "зависим"]):
        articles.append(
            _article(
                "PSY.RISK",
                "Психиатрический или наркологический риск",
                0.78,
                [evidence_item("Есть тревожное заключение психиатра/нарколога")],
            )
        )

    if not articles and factors:
        first_factor = str(factors[0])
        articles.append(
            _article(
                first_factor,
                f"Низкоуверенная подсказка по фактору {first_factor}",
                0.38,
                [evidence_item(f"Назначен вредный фактор: {first_factor}")],
            )
        )
        warnings.append("Явных rule-like оснований не найдено; показана низкоуверенная подсказка.")

    return {
        "model_version": MODEL_VERSION,
        "status": "requires_doctor_review",
        "warnings": warnings,
        "articles": articles,
    }
