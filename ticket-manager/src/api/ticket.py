from dataclasses import dataclass, field, asdict
from datetime import datetime
import uuid
from typing import Optional, Dict, Any

def _now_iso() -> str:
    return datetime.utcnow().isoformat() + 'Z'

@dataclass
class Ticket:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = ""
    description: str = ""
    status: str = "open"           # expected values: "open" | "closed"
    assigned: Optional[str] = None  # email string or None
    createdAt: str = field(default_factory=_now_iso)
    updatedAt: str = field(default_factory=_now_iso)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def get_id(self) -> str:
        return self.id

    def get_title(self) -> str:
        return self.title

    def set_title(self, title: str) -> None:
        if title != self.title:
            self.title = title
            self.updatedAt = _now_iso()

    def get_description(self) -> str:
        return self.description

    def set_description(self, description: str) -> None:
        if description != self.description:
            self.description = description
            self.updatedAt = _now_iso()

    def get_status(self) -> str:
        return self.status

    def set_status(self, status: str) -> None:
        if status not in ("open", "closed"):
            raise ValueError("status must be 'open' or 'closed'")
        if status != self.status:
            self.status = status
            self.updatedAt = _now_iso()

    def get_assigned(self) -> Optional[str]:
        return self.assigned

    def set_assigned(self, assigned: Optional[str]) -> None:
        if assigned != self.assigned:
            self.assigned = assigned
            self.updatedAt = _now_iso()

    def get_createdAt(self) -> str:
        return self.createdAt

    def get_updatedAt(self) -> str:
        return self.updatedAt
