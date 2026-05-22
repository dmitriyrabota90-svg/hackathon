# ПрофПат AI MVP Architecture

Платформа разделена на слои:

- `api`: HTTP endpoints FastAPI.
- `services`: orchestration, audit, persistence workflow.
- `parsers`: CSV/PDF extraction.
- `validators`: проверка полноты признаков по контракту ML.
- `ml`: dummy model and feature requirements.
- `models`: SQLAlchemy ORM.
- `schemas`: Pydantic DTO.

SQLite используется только для MVP. Под PostgreSQL достаточно заменить `PROFPAT_DATABASE_URL` и добавить Alembic migrations.
