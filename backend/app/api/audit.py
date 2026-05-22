from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.models.audit import AuditLog
from backend.app.schemas.audit import AuditLogRead
from backend.app.services.json_utils import loads


router = APIRouter(prefix="/audit", tags=["audit"])


def audit_log_read(log: AuditLog) -> AuditLogRead:
    return AuditLogRead(
        id=log.id,
        entity_type=log.entity_type,
        entity_id=log.entity_id,
        action=log.action,
        old_value=loads(log.old_value_json, None),
        new_value=loads(log.new_value_json, None),
        user_display_name=log.user_display_name,
        comment=log.comment,
        created_at=log.created_at,
    )


@router.get("", response_model=list[AuditLogRead])
def list_audit(
    action: str | None = None,
    entity_type: str | None = None,
    limit: int = 200,
    db: Session = Depends(get_db),
) -> list[AuditLogRead]:
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action == action)
    if entity_type:
        query = query.filter(AuditLog.entity_type == entity_type)
    logs = query.order_by(AuditLog.created_at.desc()).limit(min(max(limit, 1), 1000)).all()
    return [audit_log_read(log) for log in logs]
