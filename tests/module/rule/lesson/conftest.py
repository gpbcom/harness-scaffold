from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Callable

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from tests.module.lifecycle.tty import TtyProbe


@pytest.fixture
def write_project() -> Callable[[Path], Path]:
    def write(root: Path) -> Path:
        enforcer = {"kind": "test", "path": "tests/test_gap.py", "what": "Proves the gap."}
        files = {
            "harness.yaml": (
                "project:\n  name: demo\nlanguages: [python]\ngit:\n  host: github\n"
                "project-management:\n  tool: none\nai-tools:\n  - {id: claude-code, scope: project}\n"
                "modules:\n  rules: true\n"
            ),
            ".harness/rules/index.md": (
                '# Rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** A statement.\n'
            ),
            ".harness/rules/pages/RULE-1.md": (
                '# <a id="rule-1"></a>RULE-1: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
            ),
            ".harness/rules/enforcement.json": json.dumps({"rules": {"RULE-1": [enforcer]}}),
            "tests/test_gap.py": "x\n",
            "tests/test_other.py": "x\n",
        }
        for name, text in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return root

    return write


@pytest.fixture
def lesson_project(tmp_path: Path, write_project: Callable[[Path], Path]) -> Path:
    return write_project(tmp_path / "project")


@pytest.fixture
def probe() -> TtyProbe:
    return TtyProbe(interactive=False)


@pytest.fixture
def console(probe: TtyProbe) -> TerminalConsole:
    return TerminalConsole(probe=probe)


@pytest.fixture
def today() -> date:
    return date(2026, 12, 29)
