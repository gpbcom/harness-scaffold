from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue


def default_steps() -> List[Dict[str, JsonValue]]:
    """A fresh copy of the steps of the full valid pack."""
    return [
        {
            "name": "plan",
            "kind": "run-agent",
            "agent-kind": "planner",
            "tier": "strong",
            "reasoning": "high",
            "max-turns": 40,
        },
        {"name": "plan-approval", "kind": "stop-for-person"},
        {"name": "start-gate", "kind": "run-gate"},
        {"name": "waves", "kind": "run-agent", "max-agents": 8, "tests-first": True},
        {"name": "integrate", "kind": "integrate-handoffs"},
        {"name": "done-check", "kind": "run-gate", "rounds": 2},
        {"name": "review", "kind": "run-agent", "agent-kind": "reviewer", "tier": "strong", "rounds": 2},
        {"name": "explain", "kind": "run-agent", "agent-kind": "explainer", "tier": "mid"},
        {"name": "code-review", "kind": "stop-for-person"},
        {"name": "finish", "kind": "commit-and-publish"},
    ]


def smallest_steps() -> List[Dict[str, JsonValue]]:
    """A fresh copy of the steps of the smallest valid pack."""
    return [
        {"name": "checks", "kind": "run-gate"},
        {"name": "code-review", "kind": "stop-for-person"},
        {"name": "finish", "kind": "commit-and-publish"},
    ]


def default_pack() -> Dict[str, JsonValue]:
    """A fresh copy of the full valid pack, shaped as the shipped ``default`` pack."""
    return {"name": "default", "version": "1", "engine": ">=0.1", "steps": [*default_steps()]}


def smallest_pack() -> Dict[str, JsonValue]:
    """A fresh copy of the smallest valid pack."""
    return {"name": "tiny", "version": "1", "engine": ">=0.1", "steps": [*smallest_steps()]}
