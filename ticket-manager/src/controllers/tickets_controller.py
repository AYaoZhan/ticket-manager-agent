from flask import Blueprint, request, abort, jsonify
from ..service import tickets_service_impl as ctrl
from typing import Optional

tickets_bp = Blueprint('tickets', __name__, url_prefix='/api/tickets')


@tickets_bp.route('/', methods=['GET'])
def list_tickets():
    """Return all tickets as a JSON list.

    Delegates to the service layer which returns a Flask Response.
    """
    return ctrl.list_tickets()


@tickets_bp.route('/<tid>', methods=['GET'])
def get_ticket(tid):
    """Return a single ticket by id or 404 if not found."""
    return ctrl.get_ticket(tid)


@tickets_bp.route('/', methods=['POST'])
def create_ticket():
    """Create a ticket.

    Expects JSON payload with at least `title` (string). Optional `description`.
    Returns 201 with the created ticket.
    """
    json_data = request.get_json(silent=True)
    if not json_data or not isinstance(json_data, dict):
        abort(400, description='JSON body required')

    title = json_data.get('title')
    if not title or not isinstance(title, str):
        abort(400, description='title is required and must be a string')

    # Delegate to the service layer which performs persistence and returns a response
    return ctrl.create_ticket()


@tickets_bp.route('/<tid>', methods=['PUT'])
def update_ticket(tid):
    """Update ticket fields. Requires at least one updatable field in the body."""
    return ctrl.update_ticket(tid)


@tickets_bp.route('/<tid>/assign', methods=['PUT'])
def assign_ticket(tid):
    """Assign or unassign a ticket.

    Request JSON must include the key `assigned`. To clear assignment, set it to null.
    Example bodies:
      {"assigned": "alice@example.com"}
      {"assigned": null}
    """
    data = request.get_json(silent=True)
    if data is None:
        abort(400, description='JSON body required')

    # Require the 'assigned' key to be present (allow null to unassign)
    if 'assigned' not in data:
        abort(400, description='assigned is required (string or null)')

    assignee = data.get('assigned')
    if assignee is not None and not isinstance(assignee, str):
        abort(400, description='assigned must be a string email or null')

    return ctrl.assign_ticket(tid, assignee)

