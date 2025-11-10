#!/usr/bin/env python3
"""Instantiate an Agent with the `create_ticket` tool pre-registered.

This module assumes `agents.Agent` constructor supports registering tools via
the `tools` argument and accepts name, model, instructions and description
arguments. The script will fail at import time if these imports are missing.
"""

from agents import Agent
from .ticket_manager_tools import create_ticket


# Agent configuration
AGENT_NAME = "ticket_creator"
AGENT_MODEL = "gpt-4o-mini"
AGENT_INSTRUCTIONS = (
    "You are an automated ticket creator. When given a short user request, "
    "create a concise ticket using the 'create_ticket' tool with an informative title "
    "and helpful description. Return the created ticket's id and summary."
)


agent = Agent(
    name=AGENT_NAME,
    model=AGENT_MODEL,
    instructions=AGENT_INSTRUCTIONS,
    tools=[create_ticket],
    handoff_description="Agent that creates tickets using ticket-manager API",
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
