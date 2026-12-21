from __future__ import annotations

import io
from typing import List, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.module.adoption.instruction.extraction.extraction import InstructionExtraction
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason
from hscaffold.model.module.adoption.instruction.gap.gap import InstructionGap
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.instruction.view.view import InstructionView

STATEMENT = "Keep functions short."
CONTEXT_TEXT = "This project is a billing API."


def terminal() -> Tuple[TerminalConsole, io.StringIO]:
    out = io.StringIO()
    environment = {"TERM": "dumb", "COLUMNS": "200", "NO_COLOR": "1"}
    probe = ModeProbe(environment=environment, stdout=out, stdin=io.StringIO())
    return TerminalConsole(probe=probe), out


def a_source(line: int, excerpt: str) -> RuleSource:
    return RuleSource(
        kind=RuleSourceKind.AI_INSTRUCTION,
        path="CLAUDE.md",
        line_start=line,
        line_end=line,
        excerpt=excerpt,
        read_by="claude",
    )


def an_extraction(gaps: List[InstructionGap]) -> InstructionExtraction:
    rule = ExtractedRule(
        id="AR-01",
        statement=STATEMENT,
        origin=ExtractedRuleOrigin.INSTRUCTION,
        sources=[a_source(1, STATEMENT)],
    )
    return InstructionExtraction(
        files_read=["CLAUDE.md", "AGENT.md"],
        rules=[rule],
        context=[a_source(2, CONTEXT_TEXT), a_source(3, CONTEXT_TEXT), a_source(4, CONTEXT_TEXT)],
        gaps=gaps,
    )


def shown(extraction: InstructionExtraction) -> List[str]:
    console, out = terminal()
    InstructionView(console).display(extraction)
    return [line.rstrip() for line in out.getvalue().splitlines()]


class TestInstructionView:
    def test_an_instruction_view_is_a_terminal_view(self) -> None:
        assert issubclass(InstructionView, TerminalView)

    def test_the_first_line_is_the_summary_with_the_three_counts(self) -> None:
        lines = shown(an_extraction([]))
        expected = InstructionView.SUMMARY_LINE.format(files=2, rules=1, context=3)
        assert expected == "Read 2 instruction files: 1 rules, 3 lines of context."
        assert lines[0].endswith(expected)

    def test_an_extraction_without_a_gap_prints_no_warning(self) -> None:
        lines = shown(an_extraction([]))
        assert len(lines) == 1
        assert not [line for line in lines if "warning" in line]

    def test_an_empty_extraction_prints_a_summary_of_zeros(self) -> None:
        lines = shown(InstructionExtraction())
        assert lines[-1].endswith("Read 0 instruction files: 0 rules, 0 lines of context.")

    @pytest.mark.parametrize(
        "reason", [InstructionGapReason.BINARY, InstructionGapReason.ENCODING, InstructionGapReason.UNREADABLE]
    )
    def test_a_file_gap_prints_its_path_and_the_reason_value(self, reason: InstructionGapReason) -> None:
        gap = InstructionGap(path="CLAUDE.md", reason=reason, read_by="claude")
        lines = shown(an_extraction([gap]))
        warnings = [line for line in lines if "warning" in line]
        assert len(warnings) == 1
        assert warnings[0].endswith(InstructionView.GAP_LINE.format(path="CLAUDE.md", reason=reason.value))
        assert f"({reason.value})" in warnings[0]

    def test_an_unclaimed_file_prints_the_gap_shape(self) -> None:
        gap = InstructionGap(path=".agents/rules/x.md", reason=InstructionGapReason.UNCLAIMED, read_by="antigravity")
        warnings = [line for line in shown(an_extraction([gap])) if "warning" in line]
        assert warnings[0].endswith("Not read: .agents/rules/x.md (unclaimed).")

    def test_a_file_too_large_prints_its_size_in_bytes(self) -> None:
        gap = InstructionGap(path="AGENTS.md", reason=InstructionGapReason.TOO_LARGE, size_bytes=2000000)
        warnings = [line for line in shown(an_extraction([gap])) if "warning" in line]
        assert warnings[0].endswith("Not read: AGENTS.md (too-large, 2000000 bytes).")
        assert warnings[0].endswith(
            InstructionView.SIZE_LINE.format(path="AGENTS.md", reason="too-large", size_bytes=2000000)
        )

    @pytest.mark.parametrize("reason", [InstructionGapReason.MISSING_INCLUDE, InstructionGapReason.OUTSIDE_PROJECT])
    def test_an_include_gap_prints_its_target_path_line_and_reason(self, reason: InstructionGapReason) -> None:
        gap = InstructionGap(path="CLAUDE.md", reason=reason, line=4, target="@docs/rules.md")
        warnings = [line for line in shown(an_extraction([gap])) if "warning" in line]
        expected = InstructionView.INCLUDE_LINE.format(
            target="@docs/rules.md", path="CLAUDE.md", line=4, reason=reason.value
        )
        assert expected == f"Include not followed: @docs/rules.md in CLAUDE.md, line 4 ({reason.value})."
        assert warnings[0].endswith(expected)

    def test_there_is_one_warning_per_gap_in_order(self) -> None:
        gaps = [
            InstructionGap(path="A.md", reason=InstructionGapReason.BINARY),
            InstructionGap(path="B.md", reason=InstructionGapReason.MISSING_INCLUDE, line=1, target="@c.md"),
            InstructionGap(path="C.md", reason=InstructionGapReason.TOO_LARGE, size_bytes=5),
        ]
        warnings = [line for line in shown(an_extraction(gaps)) if "warning" in line]
        assert len(warnings) == 3
        assert "A.md" in warnings[0]
        assert "B.md" in warnings[1]
        assert "C.md" in warnings[2]

    def test_no_statement_or_excerpt_is_printed(self) -> None:
        gap = InstructionGap(path="CLAUDE.md", reason=InstructionGapReason.ENCODING)
        text = "\n".join(shown(an_extraction([gap])))
        assert STATEMENT not in text
        assert CONTEXT_TEXT not in text
