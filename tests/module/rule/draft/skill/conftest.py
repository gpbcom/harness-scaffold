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
    if "rule_add_case" not in metafunc.fixturenames:
        return
    cases: List[Tuple[str, str, Tuple[str, ...]]] = [
        ("claude-code", "project", (".claude/skills/rule-add/SKILL.md",)),
        ("codex", "project", (".agents/skills/rule-add/SKILL.md",)),
        ("gemini", "project", (".gemini/skills/rule-add/SKILL.md",)),
        ("cursor", "project", (".cursor/skills/rule-add/SKILL.md", ".grok/skills/rule-add/SKILL.md")),
        ("antigravity", "project", (".agents/skills/rule-add/SKILL.md",)),
        ("claude-code", "global", ("skills/rule-add/SKILL.md",)),
        ("gemini", "global", ("skills/rule-add/SKILL.md",)),
        ("antigravity", "global", ("skills/rule-add/SKILL.md",)),
    ]
    ids = [
        "claude_code",
        "codex",
        "gemini",
        "cursor",
        "antigravity",
        "claude_code_global",
        "gemini_global",
        "antigravity_global",
    ]
    metafunc.parametrize("rule_add_case", cases, ids=ids)


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    return ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")


@pytest.fixture
def scope(rule_add_case: Tuple[str, str, Tuple[str, ...]]) -> AiToolScope:
    return AiToolScope(rule_add_case[1])


@pytest.fixture
def expected_paths(rule_add_case: Tuple[str, str, Tuple[str, ...]]) -> List[str]:
    return list(rule_add_case[2])


@pytest.fixture
def config(rule_add_case: Tuple[str, str, Tuple[str, ...]]) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": rule_add_case[0], "scope": rule_add_case[1]}],
    }
    return HarnessConfig.model_validate(data)
