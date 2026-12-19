from __future__ import annotations

import os
from asyncio import run
from pathlib import Path
from typing import Callable, List, Optional

import pytest

from hscaffold.core.exception import SEException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.pack.exception import SERulePackRuleUnknownError
from hscaffold.module.rule.pack.removal.removal import RulePackRemoval
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.removal.helpers import REASON, a_removal, packs_of, with_pack


class TestOff:
    @pytest.mark.parametrize(("answers", "attended"), [([""], True), ([], False)])
    def test_without_a_reason_a_blank_answer_or_nobody_to_answer_changes_nothing(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource], answers: List[str], attended: bool
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        before = project.snapshot()
        flow, stream = a_removal(project, answers, attended)

        code = flow.off("TR-1")

        assert code == ExitCode.FAILURE
        assert "--reason" in stream.getvalue()
        assert project.snapshot() == before

    @pytest.mark.parametrize(("reason", "answers", "attended"), [(None, [REASON], True), (REASON, [], False)])
    def test_a_reason_removes_the_page_the_entry_the_rule_file_the_backlog_and_the_registry_key(
        self,
        tmp_path: Path,
        pack_source: Callable[[str], LocalSource],
        reason: Optional[str],
        answers: List[str],
        attended: bool,
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        flow, stream = a_removal(project, answers, attended)

        code = flow.off("TR-1", reason)

        assert code == ExitCode.SUCCESS
        assert not project.exists(".harness/rules/pages/TR-1.md")
        assert not project.exists(".harness/rules/pages/TR-1.yaml")
        assert not project.exists(".harness/rules/backlogs/TR-1.yaml")
        assert "TR-1" not in project.read(".harness/rules/index.md")
        assert "TR-1" not in project.read(".harness/rules/enforcement.json")
        assert "hscaffold upgrade" in stream.getvalue()

    def test_the_reason_is_recorded_in_the_off_list_of_the_pack(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)

        a_removal(project)[0].off("TR-1", REASON)

        entries = [entry for entry in packs_of(project) if entry["name"] == "team-rules"]
        assert len(entries) == 1
        assert entries[0]["off"] == [{"rule": "TR-1", "reason": REASON}]
        assert entries[0]["rules"] == ["TR-2"]

    def test_the_other_rule_stays_and_the_check_succeeds(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)

        a_removal(project)[0].off("TR-1", REASON)

        assert project.exists(".harness/rules/pages/TR-2.md")
        assert project.exists(".harness/rules/pages/TR-2.yaml")
        assert project.exists(".harness/rules/backlogs/TR-2.yaml")
        assert "TR-2" in project.read(".harness/rules/index.md")
        assert "TR-2" in project.read(".harness/rules/enforcement.json")
        assert "OWN-1" in project.read(".harness/rules/index.md")
        console, _ = project.console()
        assert run(RuleCheck(project.root, console=console).check()) == ExitCode.SUCCESS

    def test_the_pinned_hash_and_the_stored_copy_are_left_as_installed_and_the_check_finds_no_invalid_pack(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        source = PackSource(project.root)
        pin = source.lock.read(project.root).find(PackKind.RULE, "team-rules")
        assert pin is not None
        folder = source.store.folder(PackKind.RULE, "team-rules")
        stored = source.store.hash_of(folder)

        a_removal(project)[0].off("TR-1", REASON)

        after = source.lock.read(project.root).find(PackKind.RULE, "team-rules")
        assert after is not None
        assert after.hash == pin.hash
        assert source.store.hash_of(folder) == stored
        console, stream = project.console()
        assert run(RuleCheck(project.root, console=console).check()) == ExitCode.SUCCESS
        assert "pack-invalid" not in stream.getvalue()

    def test_a_rule_already_off_is_said_and_changes_nothing(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        a_removal(project)[0].off("TR-1", REASON)
        before = project.snapshot()
        flow, stream = a_removal(project)

        code = flow.off("TR-1", "Another reason.")

        assert code == ExitCode.SUCCESS
        assert "TR-1" in stream.getvalue()
        assert project.snapshot() == before

    @pytest.mark.parametrize("rule", ["NOPE-9", "OWN-1"])
    def test_an_unknown_rule_and_one_of_the_project_are_refused(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource], rule: str
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        before = project.snapshot()

        with pytest.raises(SERulePackRuleUnknownError):
            a_removal(project)[0].off(rule, REASON)

        assert project.snapshot() == before

    def test_a_failed_write_puts_every_file_back(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        backlog = project.root / ".harness/rules/backlogs/TR-1.yaml"
        backlog.unlink()
        backlog.mkdir()
        (backlog / "keep.txt").write_text("keep\n", encoding="utf-8")
        before = project.snapshot()
        flow = RulePackRemoval(project.root, console=project.console()[0])

        with pytest.raises(SEException):
            flow.off("TR-1", REASON)

        assert project.snapshot() == before
        assert os.path.isdir(backlog)
