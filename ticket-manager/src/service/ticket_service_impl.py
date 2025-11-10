from flask import jsonify, request, abort
from ..storage.fs_ticket_store import FilesystemTicketStore
from ..models.internal_ticket import InternalTicket
from ..api.ticket import Ticket as ApiTicket
from typing import Optional

# Instantiate a filesystem-backed store (could be replaced/swapped later)
_store = FilesystemTicketStore()


def _internal_to_api(internal: InternalTicket) -> dict:
    return internal.to_api_ticket().to_dict()


def list_tickets():
    internal_list = _store.list_all()
    return jsonify([_internal_to_api(i) for i in internal_list])


def get_ticket(tid):
    try:
        internal = _store.load(tid)
    except Exception:
        abort(404, description="Ticket not found")
    return jsonify(_internal_to_api(internal))


def create_ticket():
    data = request.get_json() or {}
    title = data.get("title")
    if not title or not isinstance(title, str):
        abort(400, description="title is required and must be a string")

    # create an ApiTicket to ensure API shape and defaults, then convert to internal for storage
    api_ticket = ApiTicket(title=title, description=data.get("description", ""))
    internal = InternalTicket.from_api_ticket(api_ticket)
    _store.save(internal)
    return jsonify(api_ticket.to_dict()), 201


def update_ticket(tid):
    data = request.get_json() or {}
    if not any(k in data for k in ("title", "description", "status")):
        abort(400, description="At least one of title, description or status must be provided")
    if "status" in data and data["status"] not in ("open", "closed"):
        abort(400, description='status must be one of: open, closed')

    try:
        internal = _store.load(tid)
    except Exception:
        abort(404, description="Ticket not found")

    # apply updates on the api layer to reuse validation / timestamp logic
    api_ticket = internal.to_api_ticket()
    if "title" in data:
        api_ticket.set_title(data["title"])
    if "description" in data:
        api_ticket.set_description(data["description"])
    if "status" in data:
        api_ticket.set_status(data["status"])

    # convert back to internal and save
    updated_internal = InternalTicket.from_api_ticket(api_ticket)
    _store.save(updated_internal)
    return jsonify(api_ticket.to_dict())


def assign_ticket(tid: str, assignee: Optional[str]):
    """Assign or unassign a ticket.

    - tid: ticket id
    - assignee: email string to assign, or None to clear assignment

    Returns JSONified API ticket on success, or aborts with 404.
    """
    try:
        internal = _store.load(tid)
    except Exception:
        abort(404, description="Ticket not found")

    api_ticket = internal.to_api_ticket()
    # assign or unassign
    api_ticket.set_assigned(assignee)

    updated_internal = InternalTicket.from_api_ticket(api_ticket)
    _store.save(updated_internal)
    return jsonify(api_ticket.to_dict())
