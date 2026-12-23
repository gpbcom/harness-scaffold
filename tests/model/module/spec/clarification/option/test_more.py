from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.option.exception import (
    SEClarificationOptionFreeWithEdit,
    SEClarificationOptionInvalidMoreEdits,
    SEClarificationOptionMoreWithoutEdit,
    SEInvalidClarificationOptionException,
)
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption

AN_EDIT: Dict[str, JsonValue] = {"page": "a/b.md", "line": 3, "before": "old", "after": "new"}
ANOTHER_EDIT: Dict[str, JsonValue] = {"page": "c/d.md", "line": 9, "before": "left", "after": "right"}


def an_option(**changes: JsonValue) -> ClarificationOption:
    data: Dict[str, JsonValue] = {"label": "Merge the two pages"}
    data.update(changes)
    return ClarificationOption.model_validate(data)


class TestOptionMoreEdits:
    def test_more_edits_defaults_to_an_empty_list(self) -> None:
        assert an_option().more_edits == []

    def test_none_becomes_an_empty_list(self) -> None:
        assert an_option(more_edits=None).more_edits == []

    def test_an_empty_list_needs_no_edit(self) -> None:
        option = an_option(more_edits=[])
        assert (option.edit, option.more_edits) == (None, [])

    def test_the_default_list_is_not_shared_between_options(self) -> None:
        assert an_option().more_edits is not an_option().more_edits

    def test_mappings_become_edits_in_their_order(self) -> None:
        option = an_option(edit=AN_EDIT, more_edits=[ANOTHER_EDIT, AN_EDIT])
        assert option.more_edits == [
            ClarificationEdit.model_validate(ANOTHER_EDIT),
            ClarificationEdit.model_validate(AN_EDIT),
        ]

    def test_edit_instances_are_accepted(self) -> None:
        edit = ClarificationEdit.model_validate(AN_EDIT)
        other = ClarificationEdit.model_validate(ANOTHER_EDIT)
        assert ClarificationOption(label="x", edit=edit, more_edits=[other]).more_edits == [other]

    def test_the_alias_is_accepted(self) -> None:
        changes: Dict[str, JsonValue] = {"edit": AN_EDIT, "more-edits": [ANOTHER_EDIT]}
        option = an_option(**changes)
        assert option.more_edits == [ClarificationEdit.model_validate(ANOTHER_EDIT)]

    @pytest.mark.parametrize("bad", ["a", 7, True, ANOTHER_EDIT, ["a"], [7], [None], [ANOTHER_EDIT, "a"]])
    def test_what_is_not_a_list_of_edits_is_refused(self, bad: JsonValue) -> None:
        with pytest.raises(SEClarificationOptionInvalidMoreEdits):
            an_option(edit=AN_EDIT, more_edits=bad)

    def test_more_edits_without_an_edit_are_refused(self) -> None:
        with pytest.raises(SEClarificationOptionMoreWithoutEdit):
            an_option(more_edits=[ANOTHER_EDIT])

    @pytest.mark.parametrize("edit", [None, AN_EDIT])
    def test_a_free_option_with_more_edits_is_refused(self, edit: JsonValue) -> None:
        with pytest.raises(SEClarificationOptionFreeWithEdit):
            an_option(free=True, edit=edit, more_edits=[ANOTHER_EDIT])

    def test_the_dump_of_an_option_without_more_edits_is_unchanged(self) -> None:
        assert an_option(edit=AN_EDIT).model_dump(mode="json", by_alias=True) == {
            "label": "Merge the two pages",
            "reason": None,
            "edit": AN_EDIT,
            "free": False,
        }

    @pytest.mark.parametrize("empty", [None, []])
    def test_the_dump_leaves_an_empty_list_out(self, empty: JsonValue) -> None:
        dumped = an_option(more_edits=empty).model_dump(mode="json", by_alias=True)
        assert "more-edits" not in dumped
        assert "more_edits" not in dumped

    def test_the_dump_holds_more_edits_under_the_alias(self) -> None:
        option = an_option(edit=AN_EDIT, more_edits=[ANOTHER_EDIT])
        assert option.model_dump(mode="json", by_alias=True)["more-edits"] == [ANOTHER_EDIT]

    @pytest.mark.parametrize(
        "changes",
        [{}, {"edit": AN_EDIT}, {"edit": AN_EDIT, "more_edits": [ANOTHER_EDIT]}],
    )
    def test_round_trip(self, changes: Dict[str, JsonValue]) -> None:
        option = an_option(**changes)
        assert ClarificationOption.model_validate(option.model_dump(mode="json", by_alias=True)) == option
        assert ClarificationOption.model_validate_json(option.model_dump_json(by_alias=True)) == option

    @pytest.mark.parametrize("exception", [SEClarificationOptionInvalidMoreEdits, SEClarificationOptionMoreWithoutEdit])
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidClarificationOptionException)
