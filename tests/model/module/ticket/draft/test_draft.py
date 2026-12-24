from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.draft.draft import TicketDraft
from hscaffold.model.module.ticket.draft.exception import (
    SEInvalidTicketDraftException,
    SETicketDraftInvalidAssumptions,
    SETicketDraftInvalidCriteria,
    SETicketDraftInvalidDelivers,
    SETicketDraftInvalidOutOfScope,
    SETicketDraftInvalidSections,
)


def valid_data() -> Dict[str, JsonValue]:
    return {"delivers": "- The models.", "criteria": "- They validate."}


class TestTicketDraft:
    def test_defaults(self) -> None:
        draft = TicketDraft.model_validate(valid_data())

        assert draft.sections == ""
        assert draft.out_of_scope == ""
        assert draft.assumptions == []
        for name in ("delivers", "criteria"):
            assert TicketDraft.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        draft = TicketDraft(
            delivers=" Delivers ",
            criteria=" Criteria ",
            sections=" - [E-F5-01](a.md): quote ",
            out_of_scope=" Nothing ",
            assumptions=[" One ", "Two"],
        )

        assert draft.delivers == "Delivers"
        assert draft.criteria == "Criteria"
        assert draft.sections == "- [E-F5-01](a.md): quote"
        assert draft.out_of_scope == "Nothing"
        assert draft.assumptions == ["One", "Two"]

    @pytest.mark.parametrize(("field", "default"), [("sections", ""), ("out-of-scope", ""), ("assumptions", [])])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        data = valid_data()
        data[field] = None

        draft = TicketDraft.model_validate(data)

        assert getattr(draft, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("delivers", "", SETicketDraftInvalidDelivers),
            ("delivers", "  ", SETicketDraftInvalidDelivers),
            ("delivers", 5, SETicketDraftInvalidDelivers),
            ("delivers", None, SETicketDraftInvalidDelivers),
            ("criteria", "", SETicketDraftInvalidCriteria),
            ("criteria", "  ", SETicketDraftInvalidCriteria),
            ("criteria", 5, SETicketDraftInvalidCriteria),
            ("criteria", None, SETicketDraftInvalidCriteria),
            ("criteria", [], SETicketDraftInvalidCriteria),
            ("criteria", [""], SETicketDraftInvalidCriteria),
            ("criteria", ["  "], SETicketDraftInvalidCriteria),
            ("criteria", [5], SETicketDraftInvalidCriteria),
            ("criteria", ["- One.", 5], SETicketDraftInvalidCriteria),
            ("sections", 5, SETicketDraftInvalidSections),
            ("sections", ["a"], SETicketDraftInvalidSections),
            ("out-of-scope", 5, SETicketDraftInvalidOutOfScope),
            ("out-of-scope", ["a"], SETicketDraftInvalidOutOfScope),
            ("assumptions", "one", SETicketDraftInvalidAssumptions),
            ("assumptions", [""], SETicketDraftInvalidAssumptions),
            ("assumptions", ["  "], SETicketDraftInvalidAssumptions),
            ("assumptions", [5], SETicketDraftInvalidAssumptions),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            TicketDraft.model_validate(data)

    @pytest.mark.parametrize(
        ("criteria", "text"),
        [(["It loads."], "- It loads."), (["It loads.", "It saves."], "- It loads.\n- It saves.")],
        ids=["one-item", "two-items"],
    )
    def test_a_list_of_criteria_is_joined_as_markdown_items(self, criteria: List[str], text: str) -> None:
        draft = TicketDraft.model_validate({**valid_data(), "criteria": criteria})

        assert draft.criteria == text

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            TicketDraft.model_validate(data)

    def test_round_trip(self) -> None:
        draft = TicketDraft.model_validate({**valid_data(), "out-of-scope": "x", "assumptions": ["a"]})

        assert TicketDraft.model_validate(draft.model_dump()) == draft
        assert TicketDraft.model_validate_json(draft.model_dump_json()) == draft

    def test_the_kebab_case_key_out_of_scope_is_read(self) -> None:
        draft = TicketDraft.model_validate({**valid_data(), "out-of-scope": "Later."})

        assert draft.out_of_scope == "Later."

    def test_the_field_name_out_of_scope_is_also_accepted(self) -> None:
        draft = TicketDraft.model_validate({**valid_data(), "out_of_scope": "Later."})

        assert draft.out_of_scope == "Later."

    def test_the_kebab_case_key_out_of_scope_is_written(self) -> None:
        dumped = TicketDraft.model_validate({**valid_data(), "out_of_scope": "Later."}).model_dump()

        assert dumped["out-of-scope"] == "Later."
        assert "out_of_scope" not in dumped

    @pytest.mark.parametrize(
        "exception",
        [
            SETicketDraftInvalidAssumptions,
            SETicketDraftInvalidCriteria,
            SETicketDraftInvalidDelivers,
            SETicketDraftInvalidOutOfScope,
            SETicketDraftInvalidSections,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTicketDraftException)
        assert issubclass(SEInvalidTicketDraftException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        draft = TicketDraft.model_validate(valid_data())

        with pytest.raises(ValidationError):
            draft.delivers = "Other"
