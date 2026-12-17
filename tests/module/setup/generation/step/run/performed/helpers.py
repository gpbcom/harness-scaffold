from __future__ import annotations

import io
from pathlib import Path

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer


def a_step(step_id: str, title: str = "A step", order: int = 1) -> SetupStep:
    return SetupStep.model_validate({"id": step_id, "title": title, "order": order, "state": "pending", "files": []})


def a_performer(tmp_path: Path) -> StepPerformer:
    config = HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "plain"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
    )
    roots = ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")
    console = TerminalConsole(probe=ModeProbe(environment={"NO_COLOR": "1"}, stdout=io.StringIO()))
    return StepPerformer(config, roots, "0.1.0", ProgressTracker(console, total_steps=3))
