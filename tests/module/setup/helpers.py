from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from hscaffold.model.module.setup.step.enums import SetupStepState
from hscaffold.model.module.setup.step.step import SetupStep

CONFIG_TEXT = "project:\n  name: demo\nlanguages:\n  - python\n"


def write_config(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    path = root / "harness.yaml"
    path.write_text(CONFIG_TEXT, encoding="utf-8")
    return path


def setup_steps() -> List[SetupStep]:
    rows = [
        ("git-init", "Git repository", []),
        ("skeleton:python", "Python skeleton", ["pyproject.toml", "src/app/__init__.py"]),
        ("module:tickets", "Tickets module", ["docs/tickets/README.md"]),
        ("harness:claude-code:project", "Claude Code harness", ["CLAUDE.md"]),
        ("verify", "Verification", []),
    ]
    return [
        SetupStep(id=step_id, title=title, order=order, state=SetupStepState.PENDING, files=files)
        for order, (step_id, title, files) in enumerate(rows, start=1)
    ]


def tree(root: Path) -> Dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}
