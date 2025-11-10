#!/usr/bin/env python3
"""MCP tools for ticket-manager

This module exposes tools decorated with `@function_tool` provided by the
`agents` package. Tools call the ticket-manager HTTP API (configured via
TICKET_API_URL) and return Python dicts or raise exceptions on error.

Tools included:
- list_tickets(filters)
- get_ticket(ticket_id)
- create_ticket(title, description)
- assign_ticket(ticket_id, assignee)
- list_assignees()
- send_assignment_email(ticket_id, assignee)

NOTE: This file depends on the external packages `agents` and `requests`.
Make sure to install the requirements before importing.
"""

import os
from typing import Any, Dict, List, Optional
import re

import requests

# Import the function_tool decorator from the agent runtime (user requested)
from agents import function_tool


TICKET_API_URL = os.environ.get("TICKET_API_URL", "http://127.0.0.1:3000")


class ToolError(Exception):
    """Generic tool error."""


class NotFoundError(ToolError):
    pass


def _full_url(path: str) -> str:
    return TICKET_API_URL.rstrip("/") + path


def _validate_email(email: str) -> bool:
    # simple email regex (not RFC-perfect, but fine for basic validation)
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))


@function_tool(strict_mode=False)
async def list_tickets(filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """List tickets with optional filters.

    Return list of tickets. Optional filters are applied as query params.

    Example filters: {"status": "open", "assigned": "alice@example.com"}
    """
    params = filters or {}
    resp = requests.get(_full_url("/api/tickets/"), params=params, timeout=10)
    if resp.status_code != 200:
        raise ToolError(f"list_tickets failed: {resp.status_code} {resp.text}")
    return resp.json()


@function_tool(strict_mode=False)
async def get_ticket(ticket_id: str) -> Dict[str, Any]:
    """Get ticket by id.

    Returns the ticket object as a dict or raises NotFoundError if missing.
    """
    if not ticket_id or not isinstance(ticket_id, str):
        raise ValueError("ticket_id must be a non-empty string")
    resp = requests.get(_full_url(f"/api/tickets/{ticket_id}"), timeout=10)
    if resp.status_code == 404:
        raise NotFoundError("ticket not found")
    if resp.status_code != 200:
        raise ToolError(f"get_ticket failed: {resp.status_code} {resp.text}")
    return resp.json()


@function_tool(strict_mode=False)
async def create_ticket(title: str, description: Optional[str] = None) -> Dict[str, Any]:
    """Create a new ticket.

    Returns the created ticket as a dict (id, title, description, etc.).
    """
    if not title or not isinstance(title, str):
        raise ValueError("title is required and must be a string")
    payload = {"title": title, "description": description or ""}
    resp = requests.post(_full_url("/api/tickets/"), json=payload, timeout=10)
    if resp.status_code not in (200, 201):
        raise ToolError(f"create_ticket failed: {resp.status_code} {resp.text}")
    return resp.json()


@function_tool(strict_mode=False)
async def assign_ticket(ticket_id: str, assignee: Optional[str]) -> Dict[str, Any]:
    """Assign or unassign a ticket.

    Pass `assignee` as an email string to assign, or `null`/None to unassign.
    """
    # allow None to unassign
    if not ticket_id or not isinstance(ticket_id, str):
        raise ValueError("ticket_id must be a non-empty string")
    if assignee is not None:
        if not isinstance(assignee, str) or not _validate_email(assignee):
            raise ValueError("assignee must be a valid email string or None")

    payload = {"assigned": assignee}
    resp = requests.put(_full_url(f"/api/tickets/{ticket_id}/assign"), json=payload, timeout=10)
    if resp.status_code == 404:
        raise NotFoundError("ticket not found")
    if resp.status_code >= 400:
        raise ToolError(f"assign_ticket failed: {resp.status_code} {resp.text}")
    return resp.json()

@function_tool(strict_mode=False)
async def send_assignment_email(ticket_id: str, assignee: str) -> Dict[str, Any]:
    """(Optional) send notification to assignee.

    This is an optional convenience tool. The project includes a minimal
    SMTP capture server under smtp/, but sending real mail requires config.
    For now this is a no-op that returns sent: False.
    """
    if not ticket_id or not isinstance(ticket_id, str):
        raise ValueError("ticket_id must be a non-empty string")
    if not assignee or not _validate_email(assignee):
        raise ValueError("assignee must be a valid email")

    # For now the tool is a no-op that returns a sent= False marker. Integrate
    # with actual SMTP or mail service later.
    return {"ticket_id": ticket_id, "assignee": assignee, "sent": False, "note": "stub - implement SMTP send"}
