#!/usr/bin/env python3
"""Instantiate an Agent that can query and filter tickets.

This agent exposes two tools: `list_tickets` and `get_ticket` from
`mcp.ticket_manager_tools`. It assumes the `agents.Agent` constructor accepts
tools, name, model and instructions parameters.
"""

from agents import Agent
from .ticket_manager_tools import list_tickets, get_ticket


AGENT_NAME = "ticket_query"
AGENT_MODEL = "gpt-4o-mini"
AGENT_INSTRUCTIONS = (
    "You are a ticket-query agent. Use 'list_tickets(filters)' to fetch tickets "
    "matching simple filters (status, assigned) and 'get_ticket(id)' to fetch a "
    "single ticket. When asked to filter tickets, return a JSON list of matching "
    "ticket ids and short summaries."
)


agent = Agent(
    name=AGENT_NAME,
    model=AGENT_MODEL,
    instructions=AGENT_INSTRUCTIONS,
    tools=[list_tickets, get_ticket],
    handoff_description="Agent that queries and filters tickets",
)

def _print_agent_tools():
    if hasattr(agent, 'list_tools'):
        print('Registered tools:', agent.list_tools())
    elif hasattr(agent, 'tools'):
        print('Registered tools (tools attribute):', getattr(agent, 'tools'))
    else:
        print('Agent instantiated; unable to introspect tools on this Agent API')


if __name__ == '__main__':
    _print_agent_tools()
