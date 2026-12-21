from __future__ import annotations

import io
import re
from datetime import UTC, datetime
from typing import Dict, List, Optional, Tuple, Union

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.enums import (
    ClarificationAnswer,
    ClarificationCheck,
    ClarificationMode,
)
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.clarification.report.report import ClarificationReport


class TestClarificationReport:
    ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
    DIGEST = "sha256:" + "a" * 64

    def _console(
        self,
        monkeypatch: pytest.MonkeyPatch,
        plain: bool,
        width: int = 120,
    ) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO()
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        environment: Dict[str, str] = {"COLUMNS": str(width), "TERM": "xterm-256color"}
        if plain:
            environment["NO_COLOR"] = "1"
        probe = ModeProbe(environment=environment, stdout=out, stdin=keys)
        return TerminalConsole(probe), out

    def _report(
        self, monkeypatch: pytest.MonkeyPatch, plain: bool, width: int = 120
    ) -> Tuple[ClarificationReport, io.StringIO]:
        console, out = self._console(monkeypatch, plain, width)
        return ClarificationReport(console), out

    def _options(self, reason: Optional[str] = "It matches the glossary.") -> List[ClarificationOption]:
        return [
            ClarificationOption(label="Use the term Order.", reason=reason),
            ClarificationOption(label="Use the term Sale.", reason="It is shorter."),
            ClarificationOption(label="Write another answer.", free=True),
        ]

    def _question(
        self,
        number: int = 1,
        check: ClarificationCheck = ClarificationCheck.GLOSSARY,
        page: str = "docs/a.md",
        line: int = 3,
        finding: str = "The term is not in the glossary.",
        options: Optional[List[ClarificationOption]] = None,
        answer: Optional[Union[int, ClarificationAnswer]] = None,
        applied: bool = False,
    ) -> ClarificationQuestion:
        closed = answer is not None
        return ClarificationQuestion(
            check=check,
            page=page,
            line=line,
            finding=finding,
            options=options if options is not None else self._options(),
            recommended=1,
            id=f"Q-{number:03d}",
            mode=ClarificationMode.ASKED,
            text_digest=self.DIGEST,
            answer=answer,
            answered_at=datetime(2026, 1, 1, tzinfo=UTC) if closed else None,
            applied=applied,
        )

    def _two(self) -> List[ClarificationQuestion]:
        return [
            self._question(1),
            self._question(2, ClarificationCheck.DATA_MODEL, "docs/b.md", 12, "The field has no type."),
        ]

    def _plain(self, shown: str) -> List[str]:
        return shown.splitlines()

    def _text(self, shown: str) -> str:
        return " ".join(self.ANSI.sub("", shown).split())

    def test_the_constants_are_pinned(self) -> None:
        assert not hasattr(ClarificationReport, "ICON")
        assert ClarificationReport.ICON_ENTRY == "question"
        assert ClarificationReport.WIDTH_COLS_MIN == 80
        assert ClarificationReport.INDENT == "   "
        assert ClarificationReport.WARNING_INDENT == "      "

    def test_the_question_icon_comes_from_the_list_of_icons(self, monkeypatch: pytest.MonkeyPatch) -> None:
        console, _ = self._console(monkeypatch, plain=False)
        assert DocumentIcons().icon(ClarificationReport.ICON_ENTRY) == "❓"
        assert ClarificationReport(console, DocumentIcons()) is not None

    def test_plain_list_has_a_heading_and_one_line_per_question(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_list(self._two(), 2)
        assert out.getvalue().splitlines() == [
            "",
            "Question  2 questions, 2 failures. They are asked one by one, or printed as warnings with no terminal.",
            "Question 1  glossary  docs/a.md  line 3  The term is not in the glossary.",
            "Question 2  data-model  docs/b.md  line 12  The field has no type.",
        ]

    def test_plain_list_is_singular_for_one_question_and_one_failure(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_list(self._two()[:1], 1)
        assert out.getvalue().splitlines()[1] == (
            "Question  1 question, 1 failure. They are asked one by one, or printed as warnings with no terminal."
        )

    def test_rich_list_starts_with_the_icon_and_each_line_ends_with_its_number(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        report, out = self._report(monkeypatch, plain=False)
        report.write_list(self._two(), 2)
        lines = self.ANSI.sub("", out.getvalue()).splitlines()
        assert lines[0] == ""
        assert lines[1] == (
            "❓ 2 questions, 2 failures. They are asked one by one, or printed as warnings with no terminal."
        )
        assert lines[2] == "  line 3    glossary       The term is not in the glossary.  (docs/a.md, question 1)"
        assert lines[3] == "  line 12   data-model     The field has no type.  (docs/b.md, question 2)"

    @pytest.mark.parametrize("plain", [True, False])
    def test_with_no_question_the_list_and_the_warnings_print_nothing(
        self, monkeypatch: pytest.MonkeyPatch, plain: bool
    ) -> None:
        report, out = self._report(monkeypatch, plain)
        report.write_list([], 0)
        report.write_warnings([])
        assert out.getvalue() == ""

    def test_plain_question_gives_the_header_the_finding_and_the_options(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_question(self._question(), 1, 3)
        assert out.getvalue().splitlines() == [
            "",
            "Question 1 of 3  glossary  docs/a.md  line 3",
            "   The term is not in the glossary.",
            "   1. Use the term Order. (recommended: It matches the glossary.)",
            "   2. Use the term Sale. (It is shorter.)",
            "   3. Write another answer.",
        ]

    def test_the_recommended_option_without_a_reason_says_only_recommended(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_question(self._question(options=self._options(reason=None)), 1, 1)
        lines = out.getvalue().splitlines()
        assert lines[3] == "   1. Use the term Order. (recommended)"

    def test_rich_question_starts_with_the_icon_and_separators(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=False)
        report.write_question(self._question(), 2, 5)
        lines = self.ANSI.sub("", out.getvalue()).splitlines()
        assert lines[0] == ""
        assert lines[1] == "❓ Question 2 of 5  ·  glossary  ·  docs/a.md  line 3"
        assert lines[3].startswith("   1. Use the term Order. (recommended")

    def test_plain_question_holds_no_icon_and_no_escape_character(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_question(self._question(), 1, 1)
        assert "❓" not in out.getvalue()
        assert "\x1b" not in out.getvalue()
        assert out.getvalue().splitlines()[1].startswith("Question")

    @pytest.mark.parametrize("plain", [True, False])
    def test_under_80_columns_the_page_the_finding_and_each_option_have_their_own_lines(
        self, monkeypatch: pytest.MonkeyPatch, plain: bool
    ) -> None:
        report, out = self._report(monkeypatch, plain, width=60)
        report.write_question(self._question(), 1, 3)
        lines = self.ANSI.sub("", out.getvalue()).splitlines()
        header = "Question 1 of 3  glossary" if plain else "❓ Question 1 of 3  ·  glossary"
        assert lines[1] == header
        assert lines[2] == "   docs/a.md  line 3"
        assert lines[3] == "   The term is not in the glossary."
        assert lines[4].startswith("   1. Use the term Order.")
        assert lines[-1] == "   3. Write another answer."

    def test_a_long_narrow_question_wraps_within_the_width_and_loses_no_text(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        finding = "The term is defined twice in two pages and the two definitions do not agree with each other."
        report, out = self._report(monkeypatch, plain=True, width=40)
        report.write_question(self._question(finding=finding), 1, 1)
        lines = out.getvalue().splitlines()
        assert all(len(line) <= 40 for line in lines)
        assert finding in " ".join(line.strip() for line in lines)
        assert "(recommended: It matches the glossary.)" in " ".join(line.strip() for line in lines)

    def test_plain_warnings_hold_the_finding_the_options_and_the_promise(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_warnings(self._two()[:1])
        assert out.getvalue().splitlines() == [
            "WARN  glossary  docs/a.md:3  The term is not in the glossary.",
            "      Options: 1 (recommended) Use the term Order; 2 Use the term Sale; 3 Write another answer.",
            "      Nothing was changed.",
        ]

    def test_narrow_warnings_put_the_page_and_the_finding_on_their_own_lines(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        report, out = self._report(monkeypatch, plain=True, width=60)
        report.write_warnings(self._two()[:1])
        lines = out.getvalue().splitlines()
        assert lines[:3] == [
            "WARN  glossary",
            "      docs/a.md:3",
            "      The term is not in the glossary.",
        ]
        assert lines[-1] == "      Nothing was changed."
        assert lines[3].startswith("      Options: 1 (recommended) Use the term Order")

    def test_plain_warnings_hold_no_icon_and_no_escape_character(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_warnings(self._two())
        assert "❓" not in out.getvalue()
        assert "\x1b" not in out.getvalue()
        assert out.getvalue().startswith("WARN")

    def test_an_edit_is_printed_unwrapped_and_indented(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True, width=40)
        edit = ClarificationEdit(page="docs/a.md", line=3, before="old", after="new")
        long_line = "- " + "word " * 20
        report.write_edit(edit, ["- old", long_line])
        assert out.getvalue().splitlines() == [
            "",
            "   Proposed edit, docs/a.md, line 3:",
            "   - old",
            "   " + long_line,
        ]

    def test_a_notice_is_one_warn_line(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_notice("The glossary check stopped with KeyError and was skipped.")
        assert out.getvalue().splitlines() == ["WARN  The glossary check stopped with KeyError and was skipped."]

    def test_the_summary_names_only_the_counts_that_are_not_zero(self, monkeypatch: pytest.MonkeyPatch) -> None:
        questions = [
            self._question(1, answer=1, applied=True),
            self._question(2, answer=2),
            self._question(3, answer=ClarificationAnswer.SKIP),
            self._question(4),
        ]
        report, out = self._report(monkeypatch, plain=True)
        report.write_summary(questions, ExitCode.FAILURE)
        assert out.getvalue().splitlines() == [
            "",
            "4 questions: 1 applied, 1 kept, 1 skipped, 1 left open. Result FAIL. Exit code 1.",
        ]

    def test_the_summary_of_one_kept_question_is_singular_and_ok(self, monkeypatch: pytest.MonkeyPatch) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_summary([self._question(1, answer=ClarificationAnswer.KEEP)], ExitCode.SUCCESS)
        assert out.getvalue().splitlines() == ["", "1 question: 1 kept. Result ok. Exit code 0."]

    def test_the_summary_of_questions_all_left_open_names_only_that_count(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        report, out = self._report(monkeypatch, plain=True)
        report.write_summary(self._two(), ExitCode.FAILURE)
        assert out.getvalue().splitlines()[1] == "2 questions: 2 left open. Result FAIL. Exit code 1."
