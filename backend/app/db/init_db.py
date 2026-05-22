from backend.app.db.session import Base, engine
from backend.app.models import audit, clinical, ml, upload


def init_db() -> None:
    # Model imports above register tables on Base.metadata.
    Base.metadata.create_all(bind=engine)
