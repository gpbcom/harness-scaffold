from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.module.adoption.instruction.rule.rule import InstructionRules


class TestInstructionRules:
    @staticmethod
    def _instruction(
        text: str,
        path: str = "CLAUDE.md",
        line_start: int = 1,
        line_end: Optional[int] = None,
        kind: InstructionKind = InstructionKind.RULE,
        enforcers: Optional[List[str]] = None,
        read_by: str = "claude-code",
    ) -> ToolInstruction:
        return ToolInstruction(
            path=path,
            read_by=read_by,
            kind=kind,
            line_start=line_start,
            line_end=line_end if line_end is not None else line_start,
            text=text,
            enforcers=enforcers or [],
        )

    def test_the_first_number_is_one_when_there_is_no_rule(self) -> None:
        assert InstructionRules().next_number([]) == 1

    def test_the_next_number_follows_the_highest_id(self) -> None:
        rules = InstructionRules()
        existing = rules.build([self._instruction("Use tabs.")], 7)

        assert existing[0].id == "AR-07"
        assert rules.next_number(existing) == 8

    def test_ids_run_from_the_first_number_with_no_gap(self) -> None:
        instructions = [
            self._instruction("Use tabs.", line_start=1),
            self._instruction("Context only.", line_start=2, kind=InstructionKind.CONTEXT),
            self._instruction("Write tests.", line_start=3),
        ]

        rules = InstructionRules().build(instructions, 3)

        assert [rule.id for rule in rules] == ["AR-03", "AR-04"]
        assert [rule.statement for rule in rules] == ["Use tabs.", "Write tests."]

    def test_a_rule_is_extracted_from_an_instruction(self) -> None:
        rules = InstructionRules().build([self._instruction("Use tabs.")], 1)

        assert rules[0].origin == ExtractedRuleOrigin.INSTRUCTION
        assert rules[0].status == ExtractedRuleStatus.EXTRACTED

    def test_a_single_line_source_has_no_line_end(self) -> None:
        rules = InstructionRules().build([self._instruction("Use tabs.", line_start=4)], 1)

        source = rules[0].sources[0]
        assert source.kind == RuleSourceKind.AI_INSTRUCTION
        assert (source.path, source.line_start, source.line_end) == ("CLAUDE.md", 4, None)
        assert (source.excerpt, source.read_by, source.tool) == ("Use tabs.", "claude-code", "claude-code")

    def test_a_several_line_source_keeps_its_line_end(self) -> None:
        rules = InstructionRules().build([self._instruction("Never commit secrets.", line_start=11, line_end=12)], 1)

        assert (rules[0].sources[0].line_start, rules[0].sources[0].line_end) == (11, 12)

    def test_a_long_statement_has_an_excerpt_of_at_most_200_characters(self) -> None:
        text = " ".join(["tabs"] * 100)

        rules = InstructionRules().build([self._instruction(text)], 1)

        excerpt = rules[0].sources[0].excerpt
        assert excerpt is not None
        assert 0 < len(excerpt) <= 200
        assert text.startswith(excerpt)

    def test_a_secret_never_reaches_the_rule_and_its_citation_stays(self) -> None:
        instruction = self._instruction("Connect with password: Hunter2-Tango.", line_start=5)

        rules = InstructionRules().build([instruction], 1)

        assert rules[0].statement == "Connect with password: [removed]."
        assert "Hunter2-Tango" not in rules[0].model_dump_json()
        assert (rules[0].sources[0].path, rules[0].sources[0].line_start) == ("CLAUDE.md", 5)

    def test_the_same_statement_from_two_files_is_one_rule_with_both_sources(self) -> None:
        instructions = [
            self._instruction("Use tabs.", path="CLAUDE.md", line_start=1),
            self._instruction("use   TABS", path="AGENTS.md", line_start=2, read_by="codex"),
        ]

        rules = InstructionRules().build(instructions, 1)

        assert len(rules) == 1
        assert rules[0].statement == "Use tabs."
        assert [(source.path, source.line_start, source.read_by) for source in rules[0].sources] == [
            ("CLAUDE.md", 1, "claude-code"),
            ("AGENTS.md", 2, "codex"),
        ]

    def test_a_source_with_the_same_path_and_lines_is_kept_once(self) -> None:
        instructions = [self._instruction("Use tabs."), self._instruction("use tabs")]

        rules = InstructionRules().build(instructions, 1)

        assert len(rules) == 1
        assert len(rules[0].sources) == 1

    def test_different_statements_stay_different_rules_in_order_of_appearance(self) -> None:
        instructions = [
            self._instruction("Use tabs.", line_start=1),
            self._instruction("Write tests.", line_start=2),
            self._instruction("Use tabs.", path="AGENTS.md", line_start=1),
        ]

        rules = InstructionRules().build(instructions, 1)

        assert [(rule.id, rule.statement, len(rule.sources)) for rule in rules] == [
            ("AR-01", "Use tabs.", 2),
            ("AR-02", "Write tests.", 1),
        ]

    def test_a_rule_is_enforced_only_with_enforcers(self) -> None:
        instructions = [
            self._instruction("Use tabs.", line_start=1),
            self._instruction("Run `tests/` often.", line_start=2, enforcers=["tests/"]),
        ]

        rules = InstructionRules().build(instructions, 1)

        assert [(rule.enforced, rule.enforcers) for rule in rules] == [(False, []), (True, ["tests/"])]

    def test_the_enforcers_of_the_same_rule_are_merged_in_order(self) -> None:
        instructions = [
            self._instruction("Run checks.", line_start=1, enforcers=["scripts/check.py"]),
            self._instruction("run checks", path="AGENTS.md", line_start=1, enforcers=["scripts/check.py", "tests/"]),
        ]

        rules = InstructionRules().build(instructions, 1)

        assert rules[0].enforcers == ["scripts/check.py", "tests/"]
        assert rules[0].enforced is True

    @pytest.mark.parametrize(
        ("enforcer", "expected", "secret"),
        [
            ("deploy password=Hunter2-Tango", "deploy password=[removed]", "Hunter2-Tango"),
            ("push ghp_Marker123456", "push [removed]", "ghp_Marker123456"),
        ],
        ids=["key-word-value", "access-token"],
    )
    def test_a_secret_in_an_enforcer_never_reaches_the_rule(self, enforcer: str, expected: str, secret: str) -> None:
        instruction = self._instruction(f"Run {enforcer} on Stop.", enforcers=[enforcer])

        rules = InstructionRules().build([instruction], 1)

        assert rules[0].enforcers == [expected]
        assert rules[0].enforced is True
        assert secret not in rules[0].statement
        assert secret not in rules[0].model_dump_json()

    def test_enforcers_that_differ_only_by_a_secret_are_merged_once(self) -> None:
        instructions = [
            self._instruction("Deploy often.", line_start=1, enforcers=["deploy password=Hunter2-Tango"]),
            self._instruction("Deploy often.", line_start=2, enforcers=["deploy password=Zebra-Quartz"]),
        ]

        rules = InstructionRules().build(instructions, 1)

        assert rules[0].enforcers == ["deploy password=[removed]"]

    def test_no_instruction_gives_no_rule(self) -> None:
        assert InstructionRules().build([], 1) == []

    def test_context_instructions_are_never_rules_and_come_back_from_context(self) -> None:
        instructions = [
            self._instruction("This is an ERP for small firms.", line_start=6, kind=InstructionKind.CONTEXT),
            self._instruction("Use tabs.", line_start=8),
            self._instruction("Our password: Hunter2-Tango.", line_start=9, kind=InstructionKind.CONTEXT),
        ]
        rules = InstructionRules()

        built = rules.build(instructions, 1)
        context = rules.context(instructions)

        assert [rule.statement for rule in built] == ["Use tabs."]
        assert [(source.kind, source.path, source.line_start) for source in context] == [
            (RuleSourceKind.AI_INSTRUCTION, "CLAUDE.md", 6),
            (RuleSourceKind.AI_INSTRUCTION, "CLAUDE.md", 9),
        ]
        assert context[0].excerpt == "This is an ERP for small firms."
        assert context[1].excerpt == "Our password: [removed]."

    def test_the_id_format_has_two_digits(self) -> None:
        assert InstructionRules.ID_FORMAT.format(number=3) == "AR-03"

    @pytest.mark.parametrize("number", [1, 9, 10, 100])
    def test_ids_follow_the_format_from_any_first_number(self, number: int) -> None:
        rules = InstructionRules().build([self._instruction("Use tabs.")], number)

        assert rules[0].id == InstructionRules.ID_FORMAT.format(number=number)
