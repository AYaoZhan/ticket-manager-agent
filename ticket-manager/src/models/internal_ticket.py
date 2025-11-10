from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any

# This module defines an InternalTicket data structure used internally by
# storage and business logic. The public API must still use `src.api.ticket.Ticket`.


@dataclass
class InternalTicket:
	id: str
	title: str
	description: str
	status: str
	assigned: Optional[str]
	createdAt: str
	updatedAt: str

	def to_dict(self) -> Dict[str, Any]:
		return asdict(self)

	@classmethod
	def from_dict(cls, d: Dict[str, Any]) -> 'InternalTicket':
		# Expect keys to match the dataclass fields; provide defaults for missing optional values
		return cls(
			id=d.get("id"),
			title=d.get("title", ""),
			description=d.get("description", ""),
			status=d.get("status", "open"),
			assigned=d.get("assigned"),
			createdAt=d.get("createdAt"),
			updatedAt=d.get("updatedAt"),
		)

	@classmethod
	def from_api_ticket(cls, api_ticket: object) -> 'InternalTicket':
		# import locally to avoid circular imports at module load time
		from ..api.ticket import Ticket as ApiTicket

		if not isinstance(api_ticket, ApiTicket):
			# allow passing dicts too
			data = api_ticket if isinstance(api_ticket, dict) else getattr(api_ticket, 'to_dict', lambda: None)()
			return cls.from_dict(data)

		d = api_ticket.to_dict()
		return cls.from_dict(d)

	def to_api_ticket(self) -> object:
		# lazy import to avoid cycles
		from ..api.ticket import Ticket as ApiTicket

		return ApiTicket(**self.to_dict())

