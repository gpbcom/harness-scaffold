from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from _pytest.python import Metafunc
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots


def pytest_generate_tests(metafunc: Metafunc) -> None:
    if "interview_case" not in metafunc.fixturenames:
        return
    cases: List[Tuple[str, str, Tuple[str, ...]]] = [
        ("claude-code", "project", (".claude/skills/interview/SKILL.md",)),
        ("codex", "project", (".agents/skills/interview/SKILL.md",)),
        ("gemini", "project", (".gemini/skills/interview/SKILL.md",)),
        ("cursor", "project", (".cursor/skills/interview/SKILL.md", ".grok/skills/interview/SKILL.md")),
        ("claude-code", "global", ("skills/interview/SKILL.md",)),
        ("gemini", "global", ("skills/interview/SKILL.md",)),
    ]
    ids = ["claude_code", "codex", "gemini", "cursor", "claude_code_global", "gemini_global"]
    metafunc.parametrize("interview_case", cases, ids=ids)


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    return ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")


@pytest.fixture
def tool_id(interview_case: Tuple[str, str, Tuple[str, ...]]) -> str:
    return interview_case[0]


@pytest.fixture
def scope(interview_case: Tuple[str, str, Tuple[str, ...]]) -> AiToolScope:
    return AiToolScope(interview_case[1])


@pytest.fixture
def expected_paths(interview_case: Tuple[str, str, Tuple[str, ...]]) -> List[str]:
    return list(interview_case[2])


@pytest.fixture
def config(interview_case: Tuple[str, str, Tuple[str, ...]]) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": interview_case[0], "scope": interview_case[1]}],
    }
    return HarnessConfig.model_validate(data)
