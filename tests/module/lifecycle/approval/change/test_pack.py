from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.module.lifecycle.approval.change.change import ChangeSetApproval
from tests.module.lifecycle.approval.change.helpers import (
    COMMAND,
    ENGINE_VERSION,
    console_for,
    expected_files,
    files_of,
    manifest_location,
    manifest_paths,
    output_of,
    pack_set,
    written_since,
)

NOTES = "notes.md"


def a_project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    (root / NOTES).write_text("my notes\n", encoding="utf-8")
    return root


class TestChangeSetForAPack:
    @pytest.mark.parametrize(
        ("prior", "kind"),
        [(None, ChangeKind.ADDED), ("different\n", ChangeKind.CHANGED), ("same", ChangeKind.UNCHANGED)],
    )
    def test_the_preview_lists_every_file_with_its_kind_and_the_reason(
        self, tmp_path: Path, prior: Optional[str], kind: ChangeKind
    ) -> None:
        root = a_project(tmp_path)
        changes = pack_set()
        for change in changes.changes:
            if prior is not None:
                text = change.content if prior == "same" else prior
                target = root / change.file.path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8")
        before = files_of(root)
        preview = ChangeSetApproval(root, ENGINE_VERSION, COMMAND, console=console_for()).preview(changes)
        assert [change.path for change in preview.changes] == changes.paths
        assert {change.kind for change in preview.changes} == {kind}
        by_path = {change.path: change for change in preview.changes}
        for required in changes.changes:
            assert by_path[required.file.path].reason == (
                f"{required.summary} ({required.caller_kind.value} {required.caller})"
            )
        assert files_of(root) == before

    def test_the_shown_preview_names_each_file_and_its_caller(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        changes = pack_set()
        console = console_for()
        asyncio.run(ChangeSetApproval(root, ENGINE_VERSION, COMMAND, dry_run=True, console=console).apply(changes))
        text = output_of(console)
        for required in changes.changes:
            assert required.file.path in text
            assert required.summary in text
            assert required.caller in text

    @pytest.mark.parametrize(("assume_yes", "answers"), [(True, ""), (False, "y\n")])
    def test_a_confirmed_set_writes_exactly_the_files_of_the_preview(
        self, tmp_path: Path, assume_yes: bool, answers: str
    ) -> None:
        root = a_project(tmp_path)
        changes = pack_set()
        before = files_of(root)
        console = console_for(answers, interactive=not assume_yes)
        code = asyncio.run(
            ChangeSetApproval(root, ENGINE_VERSION, COMMAND, assume_yes=assume_yes, console=console).apply(changes)
        )
        written = written_since(before, root)
        expected = expected_files(changes)
        assert code == ExitCode.SUCCESS
        assert set(written) == set(expected) | {manifest_location(root)}
        assert {path: written[path] for path in expected} == expected
        assert manifest_paths(root) == changes.paths
        assert files_of(root)[NOTES] == before[NOTES]
        assert set(files_of(root)) == set(before) | set(written)

    def test_a_declined_set_writes_nothing_and_succeeds(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        before = files_of(root)
        console = console_for("n\n")
        code = asyncio.run(ChangeSetApproval(root, ENGINE_VERSION, COMMAND, console=console).apply(pack_set()))
        assert code == ExitCode.SUCCESS
        assert "Nothing written." in output_of(console)
        assert files_of(root) == before

    def test_with_no_terminal_and_no_yes_nothing_is_written_and_the_line_names_yes(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        before = files_of(root)
        console = console_for("", interactive=False)
        code = asyncio.run(ChangeSetApproval(root, ENGINE_VERSION, COMMAND, console=console).apply(pack_set()))
        assert code == ExitCode.FAILURE
        assert f"hscaffold {COMMAND} --yes" in output_of(console)
        assert files_of(root) == before

    def test_a_dry_run_prints_the_preview_and_writes_nothing(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        before = files_of(root)
        console = console_for("y\n")
        changes = pack_set()
        code = asyncio.run(
            ChangeSetApproval(root, ENGINE_VERSION, COMMAND, assume_yes=True, dry_run=True, console=console).apply(
                changes
            )
        )
        assert code == ExitCode.SUCCESS
        assert changes.paths[0] in output_of(console)
        assert files_of(root) == before

    def test_a_second_apply_of_the_same_set_has_nothing_to_write(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        changes = pack_set()
        first = ChangeSetApproval(root, ENGINE_VERSION, COMMAND, assume_yes=True, console=console_for())
        assert asyncio.run(first.apply(changes)) == ExitCode.SUCCESS
        after_first: Dict[str, bytes] = files_of(root)
        console = console_for("", interactive=False)
        code = asyncio.run(ChangeSetApproval(root, ENGINE_VERSION, COMMAND, console=console).apply(changes))
        assert code == ExitCode.SUCCESS
        assert ChangeSetApproval.WRITE_QUESTION not in output_of(console)
        assert "Written:" not in output_of(console)
        assert files_of(root) == after_first
