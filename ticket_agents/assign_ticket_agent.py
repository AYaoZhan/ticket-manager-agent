#!/usr/bin/env python3
"""Instantiate an Agent with the `assign_ticket` tool pre-registered.

This assumes the `agents.Agent` constructor accepts keywords to register tools
and configure the agent (name, model, instructions). The module does not
attempt to handle missing imports — ensure `agents` and the tools module are
installed and importable in the runtime where this runs.
"""

import os
from agents import Agent
from .ticket_manager_tools import assign_ticket, list_tickets


# Agent configuration - edit as needed
AGENT_NAME = "ticket_assigner"
AGENT_MODEL = "gpt-4o-mini"

# Base instructions; we'll append the assignment context file below if present
AGENT_INSTRUCTIONS = """
	You are an automated ticket assigner.
	Use the provided tool 'assign_ticket' to assign tickets to appropriate assignees.
	If no ticket is specified, assign unassigned tickets.
	This is the list of assignees and their specialties:
	- ayao@assignee.com - login, identity, authentication, cas, sso
	- adrian.garcia@assignee.com - jenkins, devops, nexus, sonarqube
	- cdiez@assignee.com - java, spring, docker, kubernetes, helm
	- mgarcia@assignee.com - junit, test, ci/cd
	- mlonbide@assignee.com - ia, copilot, llm
	In case none of the assignees match the ticket topic, assign to others@assignee.com.
	Return concise status messages.
	"""

# If there's an assignment context file, include it verbatim in the instructions
_context_path = os.environ.get('ASSIGNMENT_CONTEXT_FILE', 'ticket_agents/assignment_context.txt')
try:
	with open(_context_path, 'r', encoding='utf-8') as _f:
		_ctx = _f.read()
	AGENT_INSTRUCTIONS += "Assignment context:\n" + _ctx + "\n"
except FileNotFoundError:
	# If the context file is missing, continue with base instructions
	pass


# Instantiate the Agent with the assign_ticket tool
agent = Agent(
	name=AGENT_NAME,
	model=AGENT_MODEL,
	instructions=AGENT_INSTRUCTIONS,
	tools=[assign_ticket, list_tickets],
	handoff_description="Agent that assigns tickets using ticket-manager API",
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
