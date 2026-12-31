from __future__ import annotations

import io
import shutil
from pathlib import Path
from typing import Callable, Dict, Optional, Sequence, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.module.setup.init.init import InitFlow
from tests.module.lifecycle.tty import TtyProbe

# The welcome, the project name and description, Python with its default toolchain, the plain Git host and its two
# branches, no project-management tool, claude-code at project scope, and the modules step (none are built).
WIZARD_ANSWERS = ["", "", "", "1", "", "plain", "", "", "none", "2", "project", "n"]


class InterruptedInput(io.StringIO):
    """An in stream whose first read past its text is a Ctrl+C."""

    def readline(self, size: int = -1) -> str:  # type: ignore[override]
        line = super().readline(size)
        if line == "":
            raise KeyboardInterrupt
        return line


FlowBuilder = Callable[..., Tuple[InitFlow, TtyProbe, Path]]
Snapshot = Callable[[Path], Dict[str, bytes]]


@pytest.fixture(autouse=True)
def git_is_installed() -> None:
    if shutil.which("git") is None:
        pytest.skip("InitFlow needs git on the path.")


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    path = tmp_path / "project"
    path.mkdir()
    return path


@pytest.fixture
def build(tmp_path: Path, folder: Path) -> FlowBuilder:
    def _build(
        answers: Sequence[str] = (),
        project: Optional[Path] = None,
        interrupt: bool = False,
        wizard_answers: Sequence[str] = tuple(WIZARD_ANSWERS),
    ) -> Tuple[InitFlow, TtyProbe, Path]:
        target = project if project is not None else folder
        text = "".join(f"{line}\n" for line in [*wizard_answers, *answers])
        probe = TtyProbe(text)
        if interrupt:
            probe.stdin = InterruptedInput(text)
        flow = InitFlow(
            folder=target,
            version="0.1.0",
            home=tmp_path / "home",
            registry=Registry([GitHostAdapter.CONTRACT]),
            console=TerminalConsole(probe=probe),
            built_modules=(),
        )
        return flow, probe, target

    return _build


@pytest.fixture
def snapshot() -> Snapshot:
    def _snapshot(root: Path) -> Dict[str, bytes]:
        return {
            str(path.relative_to(root)): path.read_bytes() if path.is_file() else b""
            for path in sorted(root.rglob("*"))
        }

    return _snapshot
