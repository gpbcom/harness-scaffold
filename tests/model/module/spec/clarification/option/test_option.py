from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.option.exception import (
    SEClarificationOptionFreeWithEdit,
    SEClarificationOptionInvalidEdit,
    SEClarificationOptionInvalidFree,
    SEClarificationOptionInvalidLabel,
    SEClarificationOptionInvalidReason,
    SEInvalidClarificationOptionException,
)
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption

AN_EDIT: Dict[str, JsonValue] = {"page": "a/b.md", "line": 3, "before": "old", "after": "new"}


def an_option(**changes: JsonValue) -> ClarificationOption:
    data: Dict[str, JsonValue] = {"label": "Use the glossary term"}
    data.update(changes)
    return ClarificationOption.model_validate(data)


class TestClarificationOption:
    def test_defaults(self) -> None:
        option = an_option()
        assert (option.label, option.reason, option.edit, option.free) == ("Use the glossary term", None, None, False)

    def test_the_label_has_no_default(self) -> None:
        with pytest.raises(ValidationError):
            ClarificationOption.model_validate({})

    def test_full_valid_construction(self) -> None:
        edit = ClarificationEdit(page="a/b.md", line=3, before="old", after="new")
        option = ClarificationOption(label="Rename", reason="The glossary says so.", edit=edit, free=False)
        assert (option.label, option.reason, option.edit, option.free) == (
            "Rename",
            "The glossary says so.",
            edit,
            False,
        )

    def test_a_free_option_without_an_edit_is_valid(self) -> None:
        option = an_option(free=True)
        assert option.free is True
        assert option.edit is None

    def test_an_edit_is_accepted_as_a_mapping(self) -> None:
        assert an_option(edit=AN_EDIT).edit == ClarificationEdit.model_validate(AN_EDIT)

    def test_an_edit_is_accepted_as_an_instance(self) -> None:
        edit = ClarificationEdit.model_validate(AN_EDIT)
        assert ClarificationOption(label="x", edit=edit).edit == edit

    def test_none_becomes_the_default(self) -> None:
        option = an_option(reason=None, edit=None, free=None)
        assert (option.reason, option.edit, option.free) == (None, None, False)

    def test_a_none_label_is_refused(self) -> None:
        with pytest.raises(SEClarificationOptionInvalidLabel):
            an_option(label=None)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("label", "", SEClarificationOptionInvalidLabel),
            ("label", "   ", SEClarificationOptionInvalidLabel),
            ("label", "one\ntwo", SEClarificationOptionInvalidLabel),
            ("label", "one\rtwo", SEClarificationOptionInvalidLabel),
            ("label", 7, SEClarificationOptionInvalidLabel),
            ("reason", "", SEClarificationOptionInvalidReason),
            ("reason", "   ", SEClarificationOptionInvalidReason),
            ("reason", "one\ntwo", SEClarificationOptionInvalidReason),
            ("reason", "one\rtwo", SEClarificationOptionInvalidReason),
            ("reason", 7, SEClarificationOptionInvalidReason),
            ("edit", "not an edit", SEClarificationOptionInvalidEdit),
            ("edit", 7, SEClarificationOptionInvalidEdit),
            ("edit", ["a"], SEClarificationOptionInvalidEdit),
            ("free", "yes", SEClarificationOptionInvalidFree),
            ("free", 1, SEClarificationOptionInvalidFree),
            ("free", "true", SEClarificationOptionInvalidFree),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_option(**{field: bad})

    def test_the_label_and_the_reason_are_stripped(self) -> None:
        option = an_option(label="  A label  ", reason="  A reason.  ")
        assert (option.label, option.reason) == ("A label", "A reason.")

    def test_a_free_option_that_carries_an_edit_is_refused(self) -> None:
        with pytest.raises(SEClarificationOptionFreeWithEdit):
            an_option(free=True, edit=AN_EDIT)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_option(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_option().label = "Other"

    @pytest.mark.parametrize(
        "exception",
        [
            SEClarificationOptionFreeWithEdit,
            SEClarificationOptionInvalidEdit,
            SEClarificationOptionInvalidFree,
            SEClarificationOptionInvalidLabel,
            SEClarificationOptionInvalidReason,
        ],
    )
    def test_each_option_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidClarificationOptionException)
        assert issubclass(SEInvalidClarificationOptionException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        option = an_option(reason="Why.", edit=AN_EDIT)
        assert ClarificationOption.model_validate(option.model_dump(by_alias=True)) == option
        assert ClarificationOption.model_validate_json(option.model_dump_json(by_alias=True)) == option
