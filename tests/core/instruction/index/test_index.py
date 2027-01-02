from __future__ import annotations

# Standard library imports
import json
import logging
from typing import ClassVar, List, Optional, Sequence

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.instruction.index.index import EnforcerIndex
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction


class TestEnforcerIndex:
    LOGGER_NAME: ClassVar[str] = "hscaffold.core.instruction.index.index"

    def _instruction(
        self,
        text: str,
        enforcers: Sequence[str] = (),
        kind: InstructionKind = InstructionKind.RULE,
    ) -> ToolInstruction:
        return ToolInstruction(
            path=".claude/rules/tickets.md",
            read_by="claude-code",
            kind=kind,
            line_start=1,
            line_end=1,
            text=text,
            enforcers=list(enforcers),
        )

    def _link(self, instructions: Sequence[ToolInstruction], content: JsonValue) -> Optional[List[ToolInstruction]]:
        return EnforcerIndex().link(instructions, json.dumps(content))

    def _enforcers(self, instructions: Sequence[ToolInstruction], content: JsonValue) -> List[List[str]]:
        linked = self._link(instructions, content)
        assert linked is not None
        return [instruction.enforcers for instruction in linked]

    def test_the_keys_of_an_enforcers_file_are_rules_and_path(self) -> None:
        assert (EnforcerIndex.RULES_KEY, EnforcerIndex.PATH_KEY) == ("rules", "path")

    def test_an_enforcer_of_an_entry_under_rules_is_linked_to_the_rule_naming_its_id(self) -> None:
        content: JsonValue = {"rules": {"TKT-1": [{"kind": "script", "path": "a/b.py", "what": "checks it"}]}}

        assert self._enforcers([self._instruction("TKT-1 One folder per ticket.")], content) == [["a/b.py"]]

    def test_a_top_level_map_without_rules_is_the_entries(self) -> None:
        content: JsonValue = {"TKT-1": [{"path": "a/b.py"}]}

        assert self._enforcers([self._instruction("TKT-1 One folder per ticket.")], content) == [["a/b.py"]]

    def test_the_members_beside_rules_are_no_entries(self) -> None:
        content: JsonValue = {"rules": {"TKT-1": ["a.py"]}, "TKT-2": ["b.py"]}
        instructions = [self._instruction("TKT-1 first."), self._instruction("TKT-2 second.")]

        assert self._enforcers(instructions, content) == [["a.py"], []]

    def test_a_leading_byte_order_mark_is_removed(self) -> None:
        text = "\ufeff" + json.dumps({"TKT-1": ["a.py"]})

        linked = EnforcerIndex().link([self._instruction("TKT-1 rule.")], text)

        assert linked is not None
        assert linked[0].enforcers == ["a.py"]

    def test_string_and_object_items_are_stripped_and_other_items_skipped(self) -> None:
        items: List[JsonValue] = [
            "  a.py ",
            {"path": " b.py "},
            "",
            "   ",
            1,
            None,
            True,
            ["c.py"],
            {},
            {"path": ""},
            {"path": "  "},
            {"path": 3},
            {"what": "no path"},
        ]

        assert self._enforcers([self._instruction("TKT-1 rule.")], {"TKT-1": items}) == [["a.py", "b.py"]]

    @pytest.mark.parametrize("value", ["a.py", {"path": "a.py"}, 3, None])
    def test_a_member_whose_value_is_no_list_is_skipped(self, value: JsonValue) -> None:
        content: JsonValue = {"TKT-1": value, "TKT-2": ["b.py"]}
        instructions = [self._instruction("TKT-1 first."), self._instruction("TKT-2 second.")]

        assert self._enforcers(instructions, content) == [[], ["b.py"]]

    @pytest.mark.parametrize(
        "text",
        [
            "TKT-4 Parallel by design, as TKT-3 says.",
            "Parallel by design (TKT-4), after TKT-3.",
        ],
    )
    def test_an_instruction_naming_several_ids_belongs_to_the_earliest_in_its_text(self, text: str) -> None:
        content: JsonValue = {"TKT-3": ["three.py"], "TKT-4": ["four.py"]}

        assert self._enforcers([self._instruction(text)], content) == [["four.py"]]

    @pytest.mark.parametrize(
        "text",
        [
            "TKT-10 ten.",
            "XTKT-1 prefixed.",
            "2TKT-1 prefixed.",
            "pre-TKT-1 prefixed.",
            "_TKT-1 prefixed.",
            "TKT-1a suffixed.",
            "TKT-1-bis suffixed.",
            "TKT-1_old suffixed.",
            "tkt-1 in lower case.",
        ],
    )
    def test_an_id_matches_only_as_a_whole_case_sensitive_token(self, text: str) -> None:
        instruction = self._instruction(text)

        linked = self._link([instruction], {"TKT-1": ["one.py"]})

        assert linked is not None
        assert linked[0] is instruction

    @pytest.mark.parametrize("text", ["TKT-1", "See [TKT-1](tkt-1.md).", "**TKT-1**: rule.", "The rule is TKT-1."])
    def test_an_id_is_found_between_punctuation(self, text: str) -> None:
        assert self._enforcers([self._instruction(text)], {"TKT-1": ["one.py"]}) == [["one.py"]]

    def test_an_id_inside_a_longer_one_is_passed_over_for_a_later_whole_one(self) -> None:
        content: JsonValue = {"TKT-1": ["one.py"]}

        assert self._enforcers([self._instruction("TKT-10 replaces TKT-1.")], content) == [["one.py"]]

    def test_the_longer_key_wins_a_tie(self) -> None:
        content: JsonValue = {"R": ["short.py"], "R.1": ["long.py"]}

        assert self._enforcers([self._instruction("R.1 rule.")], content) == [["long.py"]]

    def test_a_key_is_read_as_text_and_not_as_a_pattern(self) -> None:
        assert self._enforcers([self._instruction("RX1 rule.")], {"R.1": ["a.py"]}) == [[]]

    def test_each_enforcer_appears_once_after_the_instructions_own(self) -> None:
        instruction = self._instruction("TKT-1 rule.", enforcers=["own.py", "shared.py"])
        items: List[JsonValue] = ["new.py", "shared.py", {"path": "new.py"}, {"path": "last.py"}]

        assert self._enforcers([instruction], {"TKT-1": items}) == [["own.py", "shared.py", "new.py", "last.py"]]

    def test_a_linked_instruction_is_a_copy_and_the_given_one_is_unchanged(self) -> None:
        instruction = self._instruction("TKT-1 rule.", enforcers=["own.py"])

        linked = self._link([instruction], {"TKT-1": ["new.py"]})

        assert linked == [instruction.model_copy(update={"enforcers": ["own.py", "new.py"]})]
        assert instruction.enforcers == ["own.py"]

    def test_only_the_first_instruction_of_an_id_is_linked(self) -> None:
        instructions = [self._instruction("TKT-1 first."), self._instruction("TKT-1 second.")]

        linked = self._link(instructions, {"TKT-1": ["one.py"]})

        assert linked is not None
        assert linked[0].enforcers == ["one.py"]
        assert linked[1] is instructions[1]

    def test_a_context_instruction_is_never_changed(self) -> None:
        context = self._instruction("TKT-1 is described here.", kind=InstructionKind.CONTEXT)
        rule = self._instruction("TKT-1 rule.")

        linked = self._link([context, rule], {"TKT-1": ["one.py"]})

        assert linked is not None
        assert linked[0] is context
        assert linked[1].enforcers == ["one.py"]

    def test_the_order_and_the_unlinked_instructions_are_kept(self) -> None:
        instructions = [
            self._instruction("No id here."),
            self._instruction("TKT-2 rule."),
            self._instruction("TKT-9 rule."),
        ]

        linked = self._link(instructions, {"TKT-2": ["two.py"]})

        assert linked is not None
        assert linked is not instructions
        assert linked[0] is instructions[0]
        assert linked[1].text == "TKT-2 rule."
        assert linked[2] is instructions[2]

    def test_an_entry_no_instruction_names_adds_nothing_and_is_warned_about(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG, logger=self.LOGGER_NAME)
        instruction = self._instruction("TKT-1 rule.")

        linked = self._link([instruction], {"TKT-7": ["seven.py"]})

        assert linked is not None
        assert linked[0] is instruction
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert "TKT-7" in warnings[0].getMessage()

    def test_the_logs_never_hold_the_text_of_an_instruction(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG, logger=self.LOGGER_NAME)

        self._link([self._instruction("TKT-1 hunter2-secret.")], {"TKT-1": ["a.py"], "TKT-7": ["b.py"]})

        assert "hunter2-secret" not in caplog.text

    @pytest.mark.parametrize(
        "text",
        [
            "",
            "not json",
            "{",
            "[]",
            '"rules"',
            "3",
            "null",
            '{"rules": []}',
            '{"rules": "TKT-1"}',
            '{"rules": null}',
        ],
    )
    def test_a_text_that_is_no_enforcers_file_gives_none(self, text: str) -> None:
        assert EnforcerIndex().link([self._instruction("TKT-1 rule.")], text) is None
