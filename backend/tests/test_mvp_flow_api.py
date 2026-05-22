from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app


def _upload_csv(client: TestClient, path: Path):
    with path.open("rb") as f:
        return client.post("/api/uploads/csv", files={"file": (path.name, f, "text/csv")})


def test_predict_does_not_run_with_missing_fields(tmp_path):
    path = tmp_path / "missing.csv"
    path.write_text("full_name,age,sex\nПетров Петр,40,М\n", encoding="utf-8")

    with TestClient(app) as client:
        upload = _upload_csv(client, path)
        assert upload.status_code == 200
        upload_id = upload.json()["upload_id"]
        extracted = client.get(f"/api/uploads/{upload_id}/extracted-data").json()[0]
        response = client.post(f"/api/ml/predict/{extracted['examination_id']}")

    assert response.status_code == 409
    body = response.json()
    assert body["status"] == "not_enough_data"
    assert "profession" in body["missing_required_fields"]
    assert "harmful_factors" in body["missing_required_fields"]


def test_manual_fields_update_completeness(tmp_path):
    path = tmp_path / "manual.csv"
    path.write_text("full_name,age,sex\nСидорова Анна,35,Ж\n", encoding="utf-8")

    with TestClient(app) as client:
        upload = _upload_csv(client, path)
        upload_id = upload.json()["upload_id"]
        response = client.post(
            f"/api/uploads/{upload_id}/manual-fields",
            json={"fields": {"profession": "Лаборант", "harmful_factors": ["бензол"]}},
        )

    assert response.status_code == 200
    assert response.json()["is_complete"] is True
    assert response.json()["missing_required_fields"] == []


def test_predict_saves_prediction(tmp_path):
    path = tmp_path / "complete.csv"
    path.write_text(
        "full_name,age,sex,profession,harmful_factors,hearing_loss,work_experience_years\n"
        "Иванов Иван,45,М,Машинист,шум,true,12\n",
        encoding="utf-8",
    )

    with TestClient(app) as client:
        upload = _upload_csv(client, path)
        extracted = client.get(f"/api/uploads/{upload.json()['upload_id']}/extracted-data").json()[0]
        prediction = client.post(f"/api/ml/predict/{extracted['examination_id']}")
        assert prediction.status_code == 200
        prediction_id = prediction.json()["prediction_id"]
        fetched = client.get(f"/api/predictions/{prediction_id}")

    assert fetched.status_code == 200
    body = fetched.json()
    assert body["model_version"] == "dummy-profpat-v0.1"
    assert body["predicted_articles"][0]["article_code"] == "IV.4"


def test_doctor_decision_saves_differences(tmp_path):
    path = tmp_path / "decision.csv"
    path.write_text(
        "full_name,age,sex,profession,harmful_factors,hearing_loss\n"
        "Иванов Иван,45,М,Машинист,шум,true\n",
        encoding="utf-8",
    )

    with TestClient(app) as client:
        upload = _upload_csv(client, path)
        extracted = client.get(f"/api/uploads/{upload.json()['upload_id']}/extracted-data").json()[0]
        prediction = client.post(f"/api/ml/predict/{extracted['examination_id']}").json()
        response = client.post(
            "/api/doctor-decisions",
            json={
                "prediction_id": prediction["prediction_id"],
                "examination_id": extracted["examination_id"],
                "final_status": "needs_additional_exam",
                "selected_articles": [],
                "added_manual_articles": [{"article_code": "MANUAL.1", "article_title": "Ручная статья"}],
                "doctor_comment": "Нужно дообследование",
                "correction_reason": "additional_exam_required",
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert body["removed_model_articles"][0]["article_code"] == "IV.4"
    assert body["added_manual_articles"][0]["article_code"] == "MANUAL.1"


def test_audit_and_history_are_readable(tmp_path):
    path = tmp_path / "audit.csv"
    path.write_text(
        "full_name,age,sex,profession,harmful_factors,hearing_loss\n"
        "Иванов Иван,45,М,Машинист,шум,true\n",
        encoding="utf-8",
    )

    with TestClient(app) as client:
        upload = _upload_csv(client, path)
        extracted = client.get(f"/api/uploads/{upload.json()['upload_id']}/extracted-data").json()[0]
        client.post(f"/api/ml/predict/{extracted['examination_id']}")
        audit = client.get("/api/audit")
        history = client.get(f"/api/examinations/{extracted['examination_id']}/history")

    assert audit.status_code == 200
    assert history.status_code == 200
    assert any(item["action"] == "upload_file" for item in audit.json())
    assert all("old_value" in item and "new_value" in item for item in history.json())


def test_bad_file_extension_returns_clear_error():
    with TestClient(app) as client:
        response = client.post("/api/uploads/csv", files={"file": ("bad.txt", b"hello", "text/plain")})

    assert response.status_code == 400
    assert "Only .csv" in response.json()["detail"]
