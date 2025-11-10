"""Service package exports.

Expose the ticket service implementation under the name expected by
controllers: `tickets_service_impl`.
"""
from . import ticket_service_impl as tickets_service_impl

__all__ = ["tickets_service_impl"]
