from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue


@pytest.fixture
def harness() -> Dict[str, JsonValue]:
    return {
        "permissions": {"deny": ["Bash(git push:*)"]},
        "hooks": {
            "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "harness-guard"}]}],
        },
    }


@pytest.fixture
def team() -> Dict[str, JsonValue]:
    return {
        "permissions": {"allow": ["Bash(make test:*)"]},
        "hooks": {
            "PostToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "team-format"}]}],
        },
        "model": "team-model",
    }
