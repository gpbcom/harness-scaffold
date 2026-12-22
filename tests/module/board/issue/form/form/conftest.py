from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig


@pytest.fixture
def config_for() -> Callable[[str, Optional[str]], HarnessConfig]:
    def build(host: str, repository: Optional[str] = "acme/demo") -> HarnessConfig:
        git: Dict[str, JsonValue] = {"host": host}
        if repository is not None:
            git["repository"] = repository
        if host == "github" and repository is not None:
            git["site"] = "https://github.com"
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": [],
            "git": git,
            "project-management": {"tool": "none"},
            "ai-tools": [],
        }
        return HarnessConfig.model_validate(data)

    return build
