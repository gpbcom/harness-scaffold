from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice
from hscaffold.model.module.lifecycle.own.clash.exception import (
    SEInvalidNameClashException,
    SENameClashInvalidChoice,
    SENameClashInvalidHiddenCommand,
    SENameClashInvalidPath,
    SENameClashInvalidRenamedTo,
    SENameClashSamePath,
)

PATH = ".claude/skills/review/SKILL.md"
RENAMED_TO = ".claude/skills/team-review/SKILL.md"


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"path": PATH, "renamed-to": RENAMED_TO}
    data.update({key.replace("_", "-"): value for key, value in changes.items()})
    return data


def a_clash(**changes: JsonValue) -> NameClash:
    return NameClash.model_validate(a_data(**changes))


class TestNameClash:
    def test_defaults(self) -> None:
        clash = a_clash()
        assert clash.path == PATH
        assert clash.renamed_to == RENAMED_TO
        assert clash.choice is ClashChoice.RENAME
        assert clash.hidden_command is None

    def test_full_valid_construction(self) -> None:
        clash = NameClash(
            path=f"  {PATH}  ",
            renamed_to=f" {RENAMED_TO} ",
            choice=ClashChoice.OVERRIDE,
            hidden_command="  review  ",
        )
        assert clash.path == PATH
        assert clash.renamed_to == RENAMED_TO
        assert clash.choice is ClashChoice.OVERRIDE
        assert clash.hidden_command == "review"

    def test_none_becomes_the_default(self) -> None:
        assert a_clash(choice=None, hidden_command=None) == a_clash()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", None, SENameClashInvalidPath),
            ("path", 3, SENameClashInvalidPath),
            ("path", "", SENameClashInvalidPath),
            ("path", "   ", SENameClashInvalidPath),
            ("path", ".claude\\rules.md", SENameClashInvalidPath),
            ("path", "/etc/passwd", SENameClashInvalidPath),
            ("path", "C:/work/rules.md", SENameClashInvalidPath),
            ("path", "C:rules.md", SENameClashInvalidPath),
            ("path", ".claude//rules.md", SENameClashInvalidPath),
            ("path", ".claude/", SENameClashInvalidPath),
            ("path", "./rules.md", SENameClashInvalidPath),
            ("path", ".claude/./rules.md", SENameClashInvalidPath),
            ("path", ".claude/../rules.md", SENameClashInvalidPath),
            ("renamed_to", None, SENameClashInvalidRenamedTo),
            ("renamed_to", 3, SENameClashInvalidRenamedTo),
            ("renamed_to", "", SENameClashInvalidRenamedTo),
            ("renamed_to", "   ", SENameClashInvalidRenamedTo),
            ("renamed_to", ".claude\\rules.md", SENameClashInvalidRenamedTo),
            ("renamed_to", "/etc/passwd", SENameClashInvalidRenamedTo),
            ("renamed_to", "C:/work/rules.md", SENameClashInvalidRenamedTo),
            ("renamed_to", ".claude//rules.md", SENameClashInvalidRenamedTo),
            ("renamed_to", "./rules.md", SENameClashInvalidRenamedTo),
            ("renamed_to", ".claude/../rules.md", SENameClashInvalidRenamedTo),
            ("choice", "keep", SENameClashInvalidChoice),
            ("choice", "", SENameClashInvalidChoice),
            ("choice", 3, SENameClashInvalidChoice),
            ("hidden_command", "", SENameClashInvalidHiddenCommand),
            ("hidden_command", "   ", SENameClashInvalidHiddenCommand),
            ("hidden_command", 3, SENameClashInvalidHiddenCommand),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as caught:
            a_clash(**{field: bad})
        assert isinstance(caught.value, SEInvalidNameClashException)

    @pytest.mark.parametrize("renamed_to", [PATH, f"  {PATH}  "])
    def test_the_same_path_twice_is_refused(self, renamed_to: str) -> None:
        with pytest.raises(SENameClashSamePath):
            a_clash(renamed_to=renamed_to)

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (
            SENameClashInvalidChoice,
            SENameClashInvalidHiddenCommand,
            SENameClashInvalidPath,
            SENameClashInvalidRenamedTo,
            SENameClashSamePath,
        ):
            assert issubclass(exception, SEInvalidNameClashException)
        assert issubclass(SEInvalidNameClashException, SEInvalidModelException)

    @pytest.mark.parametrize("choice", list(ClashChoice))
    def test_a_choice_is_accepted_as_its_value(self, choice: ClashChoice) -> None:
        assert a_clash(choice=choice.value).choice is choice

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_clash(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_clash().choice = ClashChoice.REPLACE

    def test_round_trip(self) -> None:
        clash = a_clash(choice="override", hidden_command="review")
        dumped = clash.model_dump(mode="json")
        assert dumped == {"path": PATH, "renamed-to": RENAMED_TO, "choice": "override", "hidden-command": "review"}
        assert NameClash.model_validate(dumped) == clash
        assert NameClash.model_validate_json(clash.model_dump_json()) == clash
