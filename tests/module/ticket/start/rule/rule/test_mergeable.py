from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.start.rule.rule.helpers import OTHER, TICKET, a_row, a_rule, judge, write_plan


class TestStartRuleMergeable:
    def test_sharing_only_a_manifest_and_a_readme_starts_in_a_worktree(self, python_root: Path) -> None:
        write_plan(python_root, OTHER, ["pyproject.toml", "README.md"], approved=False)
        verdict = judge(a_rule(python_root, ["python"]), a_row())
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.WORKTREE
        assert verdict.reasons == []

    def test_sharing_a_manifest_and_a_source_file_is_held_by_the_source_file(self, python_root: Path) -> None:
        write_plan(python_root, OTHER, ["pyproject.toml", "src/own.py"], approved=False)
        write_plan(python_root, TICKET, ["pyproject.toml", "src/own.py"])
        verdict = judge(a_rule(python_root, ["python"]), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/own.py", ticket=OTHER)]

    def test_a_pack_that_declares_no_mergeable_file_keeps_the_lock_on_the_manifest(self, python_root: Path) -> None:
        write_plan(python_root, OTHER, ["pyproject.toml"], approved=False)
        verdict = judge(a_rule(python_root), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="pyproject.toml", ticket=OTHER)]

    def test_a_readme_is_mergeable_whatever_the_packs(self, python_root: Path) -> None:
        write_plan(python_root, OTHER, ["README.md"], approved=False)
        verdict = judge(a_rule(python_root), a_row())
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.WORKTREE

    def test_a_ticket_sharing_nothing_starts_in_the_checkout(self, python_root: Path) -> None:
        write_plan(python_root, OTHER, ["src/other.py"], approved=False)
        verdict = judge(a_rule(python_root, ["python"]), a_row())
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.CHECKOUT
