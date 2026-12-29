from __future__ import annotations

import asyncio
import io
from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.ticket.exception import SETicketIdInvalid, SETicketPlanMissing
from hscaffold.module.ticket.push.diff.diff import TicketDiff
from hscaffold.module.ticket.review.diff.diff import ReviewDiff
from tests.module.ticket.finish.finish.helpers import a_project
from tests.module.ticket.run.helpers import TICKET, a_console, git


class TestTicketDiff:
    def _a_checkout_with_changes(self, tmp_path: Path) -> Path:
        root, _ = a_project(tmp_path, extra_files=["README.md"])
        (root / "other.py").write_text("OTHER = 2\n", encoding="utf-8")
        (root / "src" / "theirs.py").write_text("THEIRS = 1\n", encoding="utf-8")
        theirs = root / "docs" / "tickets" / "T1.02"
        theirs.mkdir(parents=True)
        (theirs / "PLAN.md").write_text("# The plan of another ticket\n", encoding="utf-8")
        return root

    def _state(self, root: Path) -> Tuple[str, str]:
        return git(root, "status", "--porcelain", "--untracked-files=all"), git(root, "rev-parse", "HEAD")

    def _diff(self, root: Path) -> TicketDiff:
        return TicketDiff(root, console=a_console())

    def test_the_diff_holds_the_tracked_change_of_an_own_file(self, tmp_path: Path) -> None:
        root = self._a_checkout_with_changes(tmp_path)

        text = asyncio.run(self._diff(root).text(TICKET))

        assert "diff --git a/README.md b/README.md" in text
        assert "-# Sample\n" in text
        assert "+changed by the ticket\n" in text

    def test_the_diff_holds_each_new_own_file_in_full(self, tmp_path: Path) -> None:
        root = self._a_checkout_with_changes(tmp_path)

        text = asyncio.run(self._diff(root).text(TICKET))

        assert "+NEW = 1\n" in text
        assert "+def test_new() -> None:\n+    assert True\n" in text

    def test_the_diff_never_holds_the_files_of_another_ticket(self, tmp_path: Path) -> None:
        root = self._a_checkout_with_changes(tmp_path)

        text = asyncio.run(self._diff(root).text(TICKET))

        assert "a/other.py" not in text
        assert "OTHER = 2" not in text
        assert "THEIRS = 1" not in text
        assert "The plan of another ticket" not in text

    def test_the_diff_says_no_change_when_no_own_file_changed(self, tmp_path: Path) -> None:
        root, _ = a_project(tmp_path, changed=False)
        (root / "other.py").write_text("OTHER = 2\n", encoding="utf-8")

        text = asyncio.run(self._diff(root).text(TICKET))

        assert text == ReviewDiff.NO_CHANGE
        assert text == "No change."

    def test_show_prints_the_same_text_and_succeeds(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = self._a_checkout_with_changes(tmp_path)
        diff = self._diff(root)
        text = asyncio.run(diff.text(TICKET))
        capsys.readouterr()

        code = asyncio.run(diff.show(TICKET))

        assert code is ExitCode.SUCCESS
        assert capsys.readouterr().out == f"{text}\n"

    def test_show_on_a_terminal_prints_the_diff_verbatim(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = self._a_checkout_with_changes(tmp_path)
        long_line = " ".join(["word"] * 40)
        (root / "README.md").write_text(f"# Sample\n    assert True\n{long_line}\n", encoding="utf-8")
        stream = io.StringIO()
        monkeypatch.setattr(stream, "isatty", lambda: True)
        environment = {"TERM": "xterm-256color", "COLUMNS": "80"}
        probe = ModeProbe(environment=environment, stdout=stream, stdin=stream)
        diff = TicketDiff(root, console=TerminalConsole(probe=probe))
        text = asyncio.run(diff.text(TICKET))

        asyncio.run(diff.show(TICKET))

        assert stream.getvalue() == f"{text}\n"
        lines = stream.getvalue().split("\n")
        assert " # Sample" in lines
        assert "+    assert True" in lines
        assert f"+{long_line}" in lines

    @pytest.mark.parametrize("method", ["text", "show"])
    def test_reading_the_diff_stages_commits_and_changes_nothing(self, tmp_path: Path, method: str) -> None:
        root = self._a_checkout_with_changes(tmp_path)
        before = self._state(root)

        asyncio.run(getattr(self._diff(root), method)(TICKET))

        assert self._state(root) == before

    @pytest.mark.parametrize("method", ["text", "show"])
    @pytest.mark.parametrize("ticket_id", ["", "T1", "T1.1", "t1.01", "../T1.01"])
    def test_an_invalid_id_is_refused(self, tmp_path: Path, method: str, ticket_id: str) -> None:
        root, _ = a_project(tmp_path)

        with pytest.raises(SETicketIdInvalid):
            asyncio.run(getattr(self._diff(root), method)(ticket_id))

    @pytest.mark.parametrize("method", ["text", "show"])
    def test_a_ticket_without_a_plan_is_refused(self, tmp_path: Path, method: str) -> None:
        root, _ = a_project(tmp_path)

        with pytest.raises(SETicketPlanMissing):
            asyncio.run(getattr(self._diff(root), method)("T1.02"))
