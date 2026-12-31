from __future__ import annotations

from typing import List, Tuple

import pytest

from hscaffold.module.rule.hook.guard.reserved.reserved import ReservedOperationReader

RESERVED: Tuple[Tuple[str, ...], ...] = (
    ("gh", "pr", "merge"),
    ("gh", "pr", "ready"),
    ("gh", "project", "item-edit"),
    ("gh", "label", "delete"),
    ("gh", "workflow", "run"),
    ("gh", "release", "create"),
    ("glab", "mr", "merge"),
    ("hscaffold", "release"),
    ("hscaffold", "ticket", "approve"),
)
REMOVAL = "remove the label needs-maintainer-approval"


class TestReservedOperationReader:
    def test_the_reserved_commands_and_protected_labels_are_named(self) -> None:
        assert ReservedOperationReader.RESERVED_COMMANDS == RESERVED
        assert ReservedOperationReader.PROTECTED_LABELS == ("needs-maintainer-approval",)
        assert ReservedOperationReader.LABEL_TARGETS == (("gh", "pr"), ("gh", "issue"))

    @pytest.mark.parametrize("words", RESERVED)
    def test_a_reserved_command_is_returned_as_its_words(self, words: Tuple[str, ...]) -> None:
        assert ReservedOperationReader().find([list(words)]) == " ".join(words)

    @pytest.mark.parametrize("words", RESERVED)
    def test_a_reserved_command_is_found_after_leading_settings(self, words: Tuple[str, ...]) -> None:
        command = ["FOO=1", "HSCAFFOLD_SCHEDULED=1", *words]

        assert ReservedOperationReader().find([command]) == " ".join(words)

    @pytest.mark.parametrize("words", RESERVED)
    def test_a_valued_option_before_the_verb_is_skipped_with_its_value(self, words: Tuple[str, ...]) -> None:
        command = [words[0], "-R", "owner/repo", *words[1:]]

        assert ReservedOperationReader().find([command]) == " ".join(words)

    @pytest.mark.parametrize("words", RESERVED)
    def test_a_program_named_with_exe_is_found(self, words: Tuple[str, ...]) -> None:
        command = [f"{words[0]}.exe", *words[1:]]

        assert ReservedOperationReader().find([command]) == " ".join(words)

    @pytest.mark.parametrize("words", RESERVED)
    def test_a_reserved_command_is_found_in_a_second_simple_command(self, words: Tuple[str, ...]) -> None:
        assert ReservedOperationReader().find([["git", "status"], list(words)]) == " ".join(words)

    @pytest.mark.parametrize("target", ["pr", "issue"])
    @pytest.mark.parametrize(
        "option",
        [
            ["--remove-label", "needs-maintainer-approval"],
            ["--remove-label=needs-maintainer-approval"],
            ["--remove-label", "bug,needs-maintainer-approval"],
            ["--remove-label=needs-maintainer-approval,bug"],
            ["--remove-label", "NEEDS-MAINTAINER-APPROVAL"],
        ],
    )
    def test_the_removal_of_a_protected_label_is_found(self, target: str, option: List[str]) -> None:
        assert ReservedOperationReader().find([["gh", target, "edit", "3", *option]]) == REMOVAL

    @pytest.mark.parametrize(
        "words",
        [
            ["gh", "pr", "view", "3"],
            ["git", "status"],
            ["hscaffold", "board", "watch"],
            ["gh", "pr", "edit", "3", "--remove-label", "bug"],
            ["gh", "issue", "edit", "3", "--remove-label=bug,docs"],
        ],
    )
    def test_any_other_command_is_no_reserved_operation(self, words: List[str]) -> None:
        assert ReservedOperationReader().find([words]) is None

    def test_no_command_at_all_is_no_reserved_operation(self) -> None:
        assert ReservedOperationReader().find([]) is None
