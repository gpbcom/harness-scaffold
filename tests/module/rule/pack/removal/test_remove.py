from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Callable

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.pack.exception import SERulePackUnknownError
from hscaffold.module.rule.pack.removal.removal import RulePackRemoval
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject
from tests.module.rule.pack.removal.helpers import PACK, REASON, a_removal, packs_of, with_pack


class TestRemove:
    def test_the_rules_pages_backlogs_files_and_enforcers_of_a_pack_leave_together(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        flow, stream = a_removal(project)

        code = flow.remove(PACK, True)

        assert code == ExitCode.SUCCESS
        for rule_id in ("TR-1", "TR-2"):
            assert not project.exists(f".harness/rules/pages/{rule_id}.md")
            assert not project.exists(f".harness/rules/pages/{rule_id}.yaml")
            assert not project.exists(f".harness/rules/backlogs/{rule_id}.yaml")
            assert rule_id not in project.read(".harness/rules/index.md")
            assert rule_id not in project.read(".harness/rules/enforcement.json")
        assert not project.exists(f".harness/rules/packs/{PACK}")
        assert "hscaffold upgrade" in stream.getvalue()

    def test_its_entry_its_pin_and_its_stored_copy_leave_with_it(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        assert PackSource(project.root).lock.read(project.root).find(PackKind.RULE, PACK) is not None

        a_removal(project)[0].remove(PACK, True)

        assert [entry for entry in packs_of(project) if entry["name"] == PACK] == []
        assert PackSource(project.root).lock.read(project.root).find(PackKind.RULE, PACK) is None
        assert [path for path in project.snapshot() if PACK in path] == []

    def test_the_rules_of_the_project_stay_and_the_check_succeeds(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)

        a_removal(project)[0].remove(PACK, True)

        assert "OWN-1" in project.read(".harness/rules/index.md")
        assert project.exists(".harness/rules/pages/OWN-1.md")
        assert project.exists(".harness/rules/pages/OWN-1.yaml")
        console, _ = project.console()
        assert run(RuleCheck(project.root, console=console).check()) == ExitCode.SUCCESS

    def test_nobody_to_answer_and_no_yes_changes_nothing(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        before = project.snapshot()
        flow, stream = a_removal(project)

        code = flow.remove(PACK)

        assert code == ExitCode.FAILURE
        assert "TR-1" in stream.getvalue()
        assert "TR-2" in stream.getvalue()
        assert project.snapshot() == before

    def test_an_answer_of_no_succeeds_and_changes_nothing(
        self, tmp_path: Path, pack_source: Callable[[str], LocalSource]
    ) -> None:
        project = with_pack(tmp_path, pack_source)
        before = project.snapshot()

        code = a_removal(project, ["n"], True)[0].remove(PACK)

        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before

    def test_an_answer_of_yes_removes_the_pack(self, tmp_path: Path, pack_source: Callable[[str], LocalSource]) -> None:
        project = with_pack(tmp_path, pack_source)

        code = a_removal(project, ["y"], True)[0].remove(PACK)

        assert code == ExitCode.SUCCESS
        assert not project.exists(".harness/rules/pages/TR-1.md")

    @pytest.mark.parametrize("name", ["ghost", "python"])
    def test_an_unknown_pack_and_a_language_pack_are_refused(self, tmp_path: Path, name: str) -> None:
        rules = (
            "rules:\n  packs:\n  - name: python\n    version: 1.0.0\n    source: registry\n"
            f'    "off":\n    - rule: one-class-per-file\n      reason: {REASON}\n'
        )
        project = RulePackProject(tmp_path / "project", rules)
        before = project.snapshot()

        with pytest.raises(SERulePackUnknownError):
            RulePackRemoval(project.root, console=project.console()[0]).remove(name, True)

        assert project.snapshot() == before
