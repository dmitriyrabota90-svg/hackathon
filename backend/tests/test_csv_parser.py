from pathlib import Path

from backend.app.parsers.csv_parser import parse_csv_file


def test_parse_csv_maps_known_columns_and_preserves_unknown():
    result = parse_csv_file(Path("backend/tests/fixtures/sample_patient.csv"))

    assert result["row_count"] == 1
    record = result["records"][0]
    assert record["fields"]["profession"] == "Сварщик"
    assert record["fields"]["harmful_factors"] == ["6.1", "17"]
    assert "unknown_note" in record["unknown_columns"]
