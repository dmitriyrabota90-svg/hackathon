from typing import Any

from sqlalchemy.orm import Session

from backend.app.models.audit import AuditLog
from backend.app.services.json_utils import dumps


def write_audit_log(
    db: Session,
    *,
    entity_type: str,
    entity_id: int,
    action: str,
    old_value: Any = None,
    new_value: Any = None,
    user_display_name: str | None = "MVP user",
    comment: str | None = None,
) -> AuditLog:
    item = AuditLog(
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        old_value_json=dumps(old_value) if old_value is not None else None,
        new_value_json=dumps(new_value) if new_value is not None else None,
        user_display_name=user_display_name,
        comment=comment,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
