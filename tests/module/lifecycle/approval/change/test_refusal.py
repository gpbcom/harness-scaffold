from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.lifecycle.approval.change.change import ChangeSetApproval
from hscaffold.module.lifecycle.exception import SELifecycleDogfoodingOff
from tests.module.lifecycle.approval.change.helpers import (
    COMMAND,
    ENGINE_VERSION,
    console_for,
    files_of,
    output_of,
    rule_set,
)


def a_project_named(tmp_path: Path, name: str) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    (root / "pyproject.toml").write_text(f'[project]\nname = "{name}"\nversion = "0.1.0"\n', encoding="utf-8")
    return root


class TestChangeSetRefusal:
    def test_the_engines_own_repository_with_dogfooding_off_is_refused_and_nothing_is_written(
        self, tmp_path: Path
    ) -> None:
        root = a_project_named(tmp_path, "harness-scaffold")
        before = files_of(root)
        console = console_for()
        approval = ChangeSetApproval(root, ENGINE_VERSION, COMMAND, assume_yes=True, console=console)
        with pytest.raises(SELifecycleDogfoodingOff):
            asyncio.run(approval.apply(rule_set()))
        assert output_of(console) == ""
        assert files_of(root) == before

    def test_another_project_is_not_affected(self, tmp_path: Path) -> None:
        root = a_project_named(tmp_path, "acme-api")
        console = console_for()
        code = asyncio.run(
            ChangeSetApproval(root, ENGINE_VERSION, COMMAND, assume_yes=True, console=console).apply(rule_set())
        )
        assert code == ExitCode.SUCCESS
        assert (root / ".githooks" / "pre-commit").is_file()
