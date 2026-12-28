from __future__ import annotations

import asyncio
import io
from pathlib import Path

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.done.check.helpers import (
    CLEAN,
    PLANTED,
    TICKET_ID,
    a_done_check,
    git,
    push_to_origin,
    run_check,
    state,
    write,
)


class TestDoneParity:
    @pytest.mark.parametrize(("source", "passed"), [(CLEAN, True), (PLANTED, False)])
    def test_the_exit_codes_of_the_tools_decide_the_verdict(
        self, done_project: Path, source: str, passed: bool
    ) -> None:
        """Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``."""
        write(done_project, "src/feature.py", source)
        report = run_check(a_done_check(done_project))
        assert report.passed is passed
        lint = next(verdict for verdict in report.verdicts if verdict.name.endswith("lint"))
        assert lint.exit_code == (0 if passed else 1)

    def test_the_unfinished_work_of_another_ticket_never_reaches_the_checked_tree(self, done_project: Path) -> None:
        """Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``."""
        write(done_project, "src/feature.py", CLEAN)
        write(done_project, "src/other_ticket.py", PLANTED)
        report = run_check(a_done_check(done_project))
        assert report.passed
        assert "src/other_ticket.py" not in report.changed
        assert "src/feature.py" in report.changed

    def test_the_ticket_is_checked_with_what_the_development_branch_holds_now(
        self, tmp_path: Path, done_project: Path
    ) -> None:
        """Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``."""
        write(done_project, "src/feature.py", CLEAN)
        push_to_origin(tmp_path, {"src/merged_since.py": PLANTED})
        report = run_check(a_done_check(done_project))
        assert report.base == "origin/develop"
        assert not report.passed
        files = [failure.file for verdict in report.verdicts for failure in verdict.failures]
        assert "src/merged_since.py" in files

    def test_a_change_that_does_not_merge_onto_the_development_branch_fails_on_its_file(
        self, tmp_path: Path, done_project: Path
    ) -> None:
        """Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``."""
        write(done_project, "src/feature.py", CLEAN)
        push_to_origin(tmp_path, {"src/feature.py": "x = 2\n"})
        report = run_check(a_done_check(done_project))
        merge = report.verdicts[0]
        assert merge.status == DoneStatus.FAILED
        assert [failure.file for failure in merge.failures] == ["src/feature.py"]

    def test_the_verdict_keeps_each_check_with_its_command_exit_code_and_evidence(self, done_project: Path) -> None:
        """Proves the parity rows of ``.claude/scripts/tickets/checks.py`` and ``.claude/scripts/verification/verification.py``."""  # noqa: E501
        write(done_project, "src/feature.py", PLANTED)
        run_check(a_done_check(done_project))
        record = VerdictFile(done_project / ".git", TICKET_ID).read()
        lint = next(check for check in record.checks if check.name.endswith("lint"))
        assert not record.passed
        assert lint.command
        assert lint.exit_code == 1
        assert lint.output is not None
        assert "planted error" in (done_project / lint.output).read_text(encoding="utf-8")

    def test_each_failure_names_the_file_that_goes_back_to_its_owner(self, done_project: Path) -> None:
        """Proves the parity row of ``TKT-6``."""
        write(done_project, "src/feature.py", PLANTED)
        run_check(a_done_check(done_project))
        blockers = VerdictFile(done_project / ".git", TICKET_ID).blockers()
        assert [blocker.file for blocker in blockers] == ["src/feature.py"]

    def test_the_verification_edits_nothing_of_the_checkout(self, done_project: Path) -> None:
        """Proves the parity row of ``.claude/scripts/verification/verification.py``."""
        write(done_project, "src/feature.py", PLANTED)
        before = state(done_project)
        run_check(a_done_check(done_project))
        assert state(done_project) == before
        assert (done_project / "src" / "feature.py").read_bytes() == PLANTED.encode("utf-8")
        assert git(done_project, "stash", "list") == ""

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="The engine lacks the reuse of a passed verdict.")
    def test_a_passed_verdict_is_reused_while_the_code_is_unchanged(self, done_project: Path) -> None:
        """Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``."""
        write(done_project, "src/feature.py", CLEAN)
        first = run_check(a_done_check(done_project))
        lint = next(verdict for verdict in first.verdicts if verdict.name.endswith("lint"))
        assert lint.evidence is not None
        record = VerdictFile(done_project / ".git", TICKET_ID).read()
        output = next(check.output for check in record.checks if check.name == lint.name)
        assert output is not None
        evidence = done_project / output
        evidence.write_text("kept from the first run", encoding="utf-8")
        run_check(a_done_check(done_project))
        assert evidence.read_text(encoding="utf-8") == "kept from the first run"

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="The engine lacks a verdict bound to a candidate commit that a code change voids.",
    )
    def test_a_passed_verdict_is_void_once_the_code_it_judged_changes(self, done_project: Path) -> None:
        """Proves the parity row of ``.claude/scripts/verification/verification.py``."""
        write(done_project, "src/feature.py", CLEAN)
        run_check(a_done_check(done_project))
        write(done_project, "src/feature.py", PLANTED)
        assert not VerdictFile(done_project / ".git", TICKET_ID).read().passed

    @pytest.mark.xfail(strict=True, raises=AssertionError, reason="The engine lacks the finder of weakened tests.")
    def test_an_assertion_removed_to_pass_the_checks_is_reported(self, done_project: Path) -> None:
        """Proves the parity row of ``.claude/scripts/verification/verification.py``."""
        write(done_project, "tests/test_feature.py", "def test_feature() -> None:\n    assert 1 == 1\n")
        git(done_project, "add", "tests/test_feature.py")
        git(done_project, "commit", "-q", "-m", "Add a test")
        write(done_project, "tests/test_feature.py", "def test_feature() -> None:\n    pass\n")
        report = run_check(a_done_check(done_project))
        files = [failure.file for verdict in report.verdicts for failure in verdict.failures]
        assert "tests/test_feature.py" in files

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks an image build and scan of changed image folders."
    )
    def test_a_changed_image_folder_is_built_and_scanned(self, done_project: Path) -> None:
        """Proves the parity rows of ``TKT-6`` and ``.claude/scripts/tickets/checks.py``."""
        write(done_project, "app/Dockerfile", "FROM scratch\n")
        console = TerminalConsole(ModeProbe(plain=True, stdout=io.StringIO()))
        own = [f"docs/tickets/{TICKET_ID}/", "app/Dockerfile"]
        asyncio.run(DoneCheck(done_project, console).check(TICKET_ID, own))
        record = VerdictFile(done_project / ".git", TICKET_ID).read()
        assert any("docker" in check.command for check in record.checks)
