from __future__ import annotations

from pathlib import Path
from typing import Callable, Mapping, Optional, Sequence, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.module.setup.wizard.wizard import SetupWizard
from tests.module.lifecycle.tty import TtyProbe

BUILT_MODULES = ("tickets", "specs", "board", "rules", "qa")

# The welcome, the project name and description, typescript with its npm toolchain, the Git host and its two
# branches, the project-management tool, codex (a project-only tool, so no scope question) and the default modules.
FULL_ANSWERS = ["", "", "", "2", "npm", "", "", "", "", "3", "", "n"]

# The same, with the Git host kept from the interview.
INTERVIEW_ANSWERS = ["", "", "", "2", "npm", "", "", "3", "", "n"]


class CancellingConsole(TerminalConsole):
    """A console whose every read is a Ctrl+C."""

    def read(self, question: str) -> Optional[str]:
        raise KeyboardInterrupt


WizardBuilder = Callable[..., Tuple[SetupWizard, TtyProbe, Path]]


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    path = tmp_path / "project"
    path.mkdir()
    return path


@pytest.fixture
def build(folder: Path) -> WizardBuilder:
    def _build(
        answers: Optional[Sequence[str]] = None,
        interactive: bool = True,
        environment: Optional[Mapping[str, str]] = None,
        console_type: type = TerminalConsole,
    ) -> Tuple[SetupWizard, TtyProbe, Path]:
        script = list(FULL_ANSWERS if answers is None else answers)
        probe = TtyProbe("".join(f"{line}\n" for line in script), interactive=interactive)
        wizard = SetupWizard(
            folder=folder,
            version="0.1.0",
            registry=Registry(),
            console=console_type(probe=probe),
            environment=environment,
            built_modules=BUILT_MODULES,
        )
        return wizard, probe, folder

    return _build
