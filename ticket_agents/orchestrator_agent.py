#!/usr/bin/env python3
"""Coordinator that delegates to IA agents (hands-off pattern).

Instead of calling tool functions directly, this coordinator routes user
requests to the specialized IA agents defined in `mcp/*.py`. Each sub-agent is
expected to expose a module-level `agent` object supporting an `invoke(text)`
API. The coordinator will prefer agent.invoke(...) and only prints a clear
message if the target agent doesn't support invocation.
"""

import re
import asyncio
from agents import Agent, Runner
import sys
import os

# Load environment variables early so module-level code and submodules can
# read values like ASSIGNMENT_CONTEXT_FILE. We rely on python-dotenv being
# available in the development environment (it's listed in requirements.txt).
from dotenv import load_dotenv

# Prefer a project-root .env file (non-destructive: load_dotenv won't overwrite
# existing environment variables unless override=True is passed).
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(_PROJECT_ROOT, '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)

# If the script is executed directly (python3 mcp/orchestrator_agent.py) the
# interpreter's sys.path[0] will be the mcp/ directory, which prevents
# imports like `import mcp.ticket_manager_tools` from resolving. Add the
# project root to sys.path so package imports work consistently.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from ticket_agents import assign_ticket_agent as assign_mod
from ticket_agents import create_ticket_agent as create_mod
from ticket_agents import query_ticket_agent as query_mod
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX


ASSIGN_AGENT = assign_mod.agent
CREATE_AGENT = create_mod.agent
QUERY_AGENT = query_mod.agent

# NOTE: when executed as a script we'll start a Runner that hosts the
# `main_agent` so the orchestrator participates in the agent runtime.


# Instantiate a proper Agent from the `agents` package so this module is
# discoverable as a hands-off agent by other runtimes. It declares the
# `handoffs` mapping so the runtime can invoke the specialized agent
# instances when a handoff is requested.
AGENT_NAME = "orchestrator"
AGENT_MODEL = "gpt-4o-mini"
AGENT_INSTRUCTIONS = (
    "You are an orchestrator agent that routes user instructions to specialized "
    "ticket-management agents: assigner, creator and query. Do not perform low-level "
    "operations yourself; instead, forward the user's intent as text to the appropriate "
    "agent. Return concise, actionable summaries of what the delegated agent did."
)

main_agent = Agent(
    name=AGENT_NAME,
    model=AGENT_MODEL,
    instructions=AGENT_INSTRUCTIONS,
    handoffs=[ASSIGN_AGENT, CREATE_AGENT, QUERY_AGENT],
    handoff_description=RECOMMENDED_PROMPT_PREFIX,
)

async def assign_ticket_task():
    """create the aggent assign_ticket_agent"""
    while True:
        result = await Runner.run(
            starting_agent=main_agent,
            input="""
                    Asigna automáticamente los tickets que no estén asignados.
                    """
        )
        print(result.final_output)
        await asyncio.sleep(300)  # wait 5 minutes  

async def main():
    """Start a Runner using the created `main_agent`.

    This will construct a Runner from the `agents` runtime and start it. The
    function prefers `run()` then `start()` as the runner entrypoint.
    """
    # start the background scheduled job
    asyncio.create_task(assign_ticket_task())

    # Use a non-blocking input so the event loop can continue running scheduled
    # tasks while we wait for user input. Run `input()` in a thread to avoid
    # blocking the loop.
    while True:
        user_input = await asyncio.to_thread(input, "Ticket-Agent Prompt: ")
        if user_input.lower() == "exit":
            print("Exiting orchestrator.")
            break
        result = await Runner.run(
            starting_agent=main_agent,
            input=user_input
        )
        print(getattr(result, "final_output", result))

if __name__ == '__main__':
    asyncio.run(main())

