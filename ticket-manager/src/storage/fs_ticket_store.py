from pathlib import Path
import json
import os
import tempfile
from typing import List, Optional
from ..models.internal_ticket import InternalTicket

class TicketNotFoundError(Exception):
    pass

class FilesystemTicketStore:
    def __init__(self, base_dir: Optional[Path] = None):
        # default base_dir is the workspace root (one level above the ticket-manager project)
        # This places persisted tickets in the shared `tickets/` folder at the workspace root.
        if base_dir is None:
            # file is .../ticket-manager/src/storage/fs_ticket_store.py
            # parents[3] -> workspace root (/home/.../ticket-manager-agent)
            base_dir = Path(__file__).resolve().parents[3]
        # use the top-level 'tickets' directory (plural) per project convention
        self.store_dir = Path(base_dir) / "tickets"
        self.store_dir.mkdir(parents=True, exist_ok=True)

    def _path_for(self, ticket_id: str) -> Path:
        return self.store_dir / f"{ticket_id}.json"

    def save(self, ticket: InternalTicket) -> None:
        p = self._path_for(ticket.id)
        # Write to a temporary file in the same directory then atomically replace the target.
        # This avoids partial files on crash and ensures updates overwrite the existing file.
        tmp_fd, tmp_path = tempfile.mkstemp(dir=str(self.store_dir), prefix=f"{ticket.id}.", suffix=".tmp")
        try:
            with os.fdopen(tmp_fd, 'w', encoding='utf-8') as f:
                json.dump(ticket.to_dict(), f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            # atomic replace
            os.replace(tmp_path, str(p))
        finally:
            # cleanup if anything left
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass

    def load(self, ticket_id: str) -> InternalTicket:
        p = self._path_for(ticket_id)
        if not p.exists():
            raise TicketNotFoundError(f"Ticket '{ticket_id}' not found")
        with p.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return InternalTicket.from_dict(data)

    def delete(self, ticket_id: str) -> None:
        p = self._path_for(ticket_id)
        if not p.exists():
            raise TicketNotFoundError(f"Ticket '{ticket_id}' not found")
        p.unlink()

    def list_all(self) -> List[InternalTicket]:
        tickets: List[InternalTicket] = []
        for p in sorted(self.store_dir.glob("*.json")):
            with p.open("r", encoding="utf-8") as f:
                data = json.load(f)
            tickets.append(InternalTicket.from_dict(data))
        return tickets
