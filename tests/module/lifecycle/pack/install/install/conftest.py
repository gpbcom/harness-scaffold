from __future__ import annotations

# Standard library imports
import asyncio
import io
from pathlib import Path
from typing import Callable, Sequence, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.pack.install.install import PackInstall
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.pack.install.install.helpers import put_on_path
from tests.module.rule.pack.project import RulePackProject


@pytest.fixture
def pack_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]:
    return RulePackProject.trust(tmp_path, monkeypatch)


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> RulePackProject:
    put_on_path(tmp_path / "bin", monkeypatch)
    return RulePackProject(tmp_path / "project")


@pytest.fixture
def flow() -> Callable[..., Tuple[PackInstall, io.StringIO]]:
    """Build a PackInstall of a project, with its scripted answers and its output."""

    def build(
        project: RulePackProject, answers: Sequence[str] = (), attended: bool = False
    ) -> Tuple[PackInstall, io.StringIO]:
        console, stream = project.console(answers=answers, attended=attended)
        return PackInstall(project.root, console=console), stream

    return build


@pytest.fixture
def add(flow: Callable[..., Tuple[PackInstall, io.StringIO]]) -> Callable[..., Tuple[ExitCode, str]]:
    """Add a local pack, and give the exit code and what was printed."""

    def run(
        project: RulePackProject,
        kind: PackKind,
        source: LocalSource,
        answers: Sequence[str] = (),
        attended: bool = False,
        assume_yes: bool = False,
    ) -> Tuple[ExitCode, str]:
        install, stream = flow(project, answers, attended)
        code = asyncio.run(install.add(kind, source.url, assume_yes=assume_yes))
        return code, stream.getvalue()

    return run
