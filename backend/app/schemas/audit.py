from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AuditLogRead(BaseModel):
    id: int
    entity_type: str
    entity_id: int
    action: str
    old_value: Any | None
    new_value: Any | None
    user_display_name: str | None
    comment: str | None
    created_at: datetime
