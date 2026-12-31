from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, Dict, List, Sequence

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.tty import TtyProbe
from tests.module.qa.persona.flow.helpers import SnapshotAdapter

CONFIG_TEXT = (
    "project:\n  name: demo\nlanguages:\n- python\ngit:\n  host: github\nproject-management:\n  tool: none\n"
    "ai-tools:\n- id: claude-code\n  scope: project\n"
)
SPEC_PAGES = (
    "01-users/personas/u01-field-technician.md",
    "02-functional/f01-orders/use-cases/uc-f1-01-place-an-order.md",
)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _project(tmp_path: Path, qa: bool) -> Path:
    root = tmp_path / "project"
    _write(root / "harness.yaml", CONFIG_TEXT + f"modules:\n  qa: {'true' if qa else 'false'}\n")
    for page in SPEC_PAGES:
        _write(root / "docs" / "specs" / page, "# A page\n")
    _write(root / "docs" / "specs" / "README.md", "# Specifications\n")
    _write(root / "src" / "app.py", "SECRET = 1\n")
    (tmp_path / "home").mkdir()
    return root


@pytest.fixture(autouse=True)
def _private_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the journal, throttle and credit files of the agent calls under ``tmp_path``."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("USERPROFILE", str(tmp_path / "home"))


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return _project(tmp_path, True)


@pytest.fixture
def off_project(tmp_path: Path) -> Path:
    return _project(tmp_path, False)


@pytest.fixture
def roots(tmp_path: Path) -> Callable[[Path], ScopeRoots]:
    return lambda root: ScopeRoots(project=root, home=tmp_path / "home")


@pytest.fixture
def probe() -> TtyProbe:
    return TtyProbe(interactive=False)


@pytest.fixture
def console(probe: TtyProbe) -> TerminalConsole:
    return TerminalConsole(probe=probe)


@pytest.fixture
def adapter_for(tmp_path: Path) -> Callable[[Sequence[str]], SnapshotAdapter]:
    def build(answers: Sequence[str]) -> SnapshotAdapter:
        folder = tmp_path / f"stand-in-{len(list(tmp_path.glob('stand-in-*')))}"
        folder.mkdir()
        return SnapshotAdapter(answers, folder)

    return build


@pytest.fixture
def record() -> Callable[..., Dict[str, JsonValue]]:
    def build(persona_id: str, name: str, refs: List[JsonValue]) -> Dict[str, JsonValue]:
        return {
            "id": persona_id,
            "spec-name": name,
            "spec-refs": refs,
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "intermediate",
            "language": "en-GB",
            "device": {"viewport": [1366, 768]},
            "vocabulary": ["work order"],
            "never-does": ["use the console"],
            "habits": ["keyboard first"],
            "priority": "pilot",
            "status": "draft",
        }

    return build


@pytest.fixture
def answer() -> Callable[..., str]:
    def build(records: Sequence[Dict[str, JsonValue]], denied: Sequence[str] = ()) -> str:
        return json.dumps({"personas": list(records), "denied": list(denied)})

    return build
