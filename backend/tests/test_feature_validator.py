from backend.app.validators.feature_validator import validate_ml_features


def test_validate_ml_features_complete_required_fields():
    result = validate_ml_features(
        {
            "age": 45,
            "sex": "М",
            "profession": "Сварщик",
            "harmful_factors": ["6.1", "17"],
            "hearing_loss": {"value": True, "confidence": 0.6},
        }
    )

    assert result["is_complete"] is True
    assert result["missing_required_fields"] == []
    assert result["low_confidence_fields"] == ["hearing_loss"]


def test_validate_ml_features_missing_required_fields():
    result = validate_ml_features({"age": "", "sex": "Ж"})

    assert result["is_complete"] is False
    assert set(result["missing_required_fields"]) == {"age", "profession", "harmful_factors"}
