from __future__ import annotations

import shutil
from datetime import UTC, datetime
from pathlib import Path

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.sequence.plan.plan import SetupPlan
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from tests.module.setup.scripted_runner import ScriptedStepRunner

needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed")


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    return ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")


@pytest.fixture
def config() -> HarnessConfig:
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "plain"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
    )


@pytest.fixture
def interrupted(roots: ScopeRoots, config: HarnessConfig) -> Path:
    """A project whose setup stopped after its first step."""
    roots.project.mkdir(parents=True)
    HarnessConfigFile().write(config, roots.project / "harness.yaml")
    steps = SetupPlan(PackSet(), AdapterLookup()).steps(config)
    state = SetupSequence(roots.project, ScriptedStepRunner()).begin(steps, "0.1.0")
    now = datetime.now(UTC)
    first = state.ordered_steps()[0].as_pending().as_running(now).as_done(now)
    SetupStateFile().save(state.with_step(first), roots.project)
    return roots.project
