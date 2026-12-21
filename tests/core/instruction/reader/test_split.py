from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from tests.core.instruction.reader.stand_in_reader import StandInReader


class TestSplit:
    LINES: ClassVar[List[str]] = [
        "---",
        "description: Style",
        "---",
        "# Title",
        "",
        "This is an ERP for small firms.",
        "",
        "You must run the tests before a commit.",
        "",
        "- Use four spaces.",
        "- Never commit secrets,",
        "  even in tests.",
        "1. Keep lines short.",
        "",
        "```bash",
        "- not a rule",
        "```",
        "| a | b |",
    ]
    EXPECTED: ClassVar[List[Tuple[InstructionKind, int, int, str]]] = [
        (InstructionKind.CONTEXT, 6, 6, "This is an ERP for small firms."),
        (InstructionKind.RULE, 8, 8, "You must run the tests before a commit."),
        (InstructionKind.RULE, 10, 10, "Use four spaces."),
        (InstructionKind.RULE, 11, 12, "Never commit secrets, even in tests."),
        (InstructionKind.RULE, 13, 13, "Keep lines short."),
    ]

    def summary(self, text: str) -> List[Tuple[InstructionKind, int, int, str]]:
        return [(i.kind, i.line_start, i.line_end, i.text) for i in StandInReader().split("AGENTS.md", text)]

    def test_the_example_of_the_interface_is_split_line_for_line(self) -> None:
        assert self.summary("\n".join(self.LINES)) == self.EXPECTED

    @pytest.mark.parametrize(
        "text",
        [
            "\r\n".join(LINES),
            "\r".join(LINES),
            "\ufeff" + "\n".join(LINES),
        ],
        ids=["crlf", "cr-only", "byte-order-mark"],
    )
    def test_other_line_endings_and_a_byte_order_mark_give_the_same_instructions(self, text: str) -> None:
        assert self.summary(text) == self.EXPECTED

    def test_a_bullet_with_a_backticked_script_gets_that_enforcer(self) -> None:
        instructions = StandInReader().split("AGENTS.md", "- Run `scripts/check.py` before a commit.")
        assert instructions[0].enforcers == ["scripts/check.py"]

    def test_an_include_only_line_is_no_instruction(self) -> None:
        assert StandInReader().split("AGENTS.md", "@AGENT.md\n\n@docs/rules.md  @other.md") == []

    def test_every_instruction_carries_the_path_and_the_reader_id(self) -> None:
        instructions = StandInReader().split("docs/rules.md", "\n".join(self.LINES))
        assert {(i.path, i.read_by) for i in instructions} == {("docs/rules.md", "stand-in")}

    @pytest.mark.parametrize("text", ["", "\n\n", "   \n"])
    def test_an_empty_text_gives_no_instruction(self, text: str) -> None:
        assert StandInReader().split("AGENTS.md", text) == []
