from __future__ import annotations

# Standard library imports
from typing import Dict, List, Set, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.wiring.helpers import agent_frontmatter, agent_path, read_json

ROLE_NAMES: Tuple[str, ...] = (
    "Architect",
    "Backend Engineer",
    "Frontend Engineer",
    "Test Engineer",
    "Code Reviewer",
    "Release Engineer",
)

ROLE_AGENTS: Dict[str, Tuple[str, ...]] = {
    "Architect": ("planner",),
    "Backend Engineer": ("implementer",),
    "Frontend Engineer": ("frontend-implementer",),
    "Test Engineer": ("test-writer", "verifier"),
    "Code Reviewer": ("reviewer",),
    "Release Engineer": ("integrator",),
}


def roles() -> List[Dict[str, JsonValue]]:
    found = read_json(".claude/roles.json")["roles"]
    assert isinstance(found, list)
    return [record for record in found if isinstance(record, dict)]


def role(name: str) -> Dict[str, JsonValue]:
    for record in roles():
        if record.get("name") == name:
            return record
    raise AssertionError(f"No role named {name!r}.")


def agent_tools(agent: str) -> Set[str]:
    tools = agent_frontmatter(agent_path(agent)).get("tools", "")
    return {tool.strip() for tool in tools.split(",") if tool.strip()}
