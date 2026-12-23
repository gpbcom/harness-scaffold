from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import yaml
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig


def config_of(
    host: str,
    rebase: Optional[bool] = None,
    languages: Optional[List[str]] = None,
    development_branch: str = "develop",
) -> HarnessConfig:
    git: Dict[str, JsonValue] = {"host": host, "development-branch": development_branch}
    if rebase is not None:
        git["rebase-after-merge"] = rebase
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": list(languages or ["python"]),
        "git": git,
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def jobs_of(host: str, text: str) -> Dict[str, JsonValue]:
    """Give the jobs of a parsed pipeline text, under ``jobs`` on GitHub and at the top level elsewhere."""
    loaded = yaml.safe_load(text)
    return loaded["jobs"] if host == "github" else loaded


def job_of(host: str, text: str, name: str = "rebase") -> Dict[str, JsonValue]:
    """Give one job of a parsed pipeline text, checked to be a mapping."""
    return TypeAdapter(Dict[str, JsonValue]).validate_python(jobs_of(host, text)[name])
