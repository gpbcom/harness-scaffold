from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import PersonaVerdict
from hscaffold.model.module.qa.verdict.entry.entry import PersonaVerdictEntry
from hscaffold.model.module.qa.verdict.entry.exception import (
    SEInvalidPersonaVerdictEntryException,
    SEPersonaVerdictEntryInvalidPersonaId,
    SEPersonaVerdictEntryInvalidVerdict,
)


def valid_data() -> Dict[str, JsonValue]:
    return {"persona-id": "buyer", "verdict": "usable"}


class TestPersonaVerdictEntry:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            PersonaVerdictEntry.model_validate({})
        for name in ("persona_id", "verdict"):
            assert PersonaVerdictEntry.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        entry = PersonaVerdictEntry(persona_id=" buyer ", verdict=PersonaVerdict.NOT_USABLE)
        assert entry.persona_id == "buyer"
        assert entry.verdict is PersonaVerdict.NOT_USABLE

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("persona-id", SEPersonaVerdictEntryInvalidPersonaId),
            ("verdict", SEPersonaVerdictEntryInvalidVerdict),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            PersonaVerdictEntry.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("persona-id", "", SEPersonaVerdictEntryInvalidPersonaId),
            ("persona-id", "  ", SEPersonaVerdictEntryInvalidPersonaId),
            ("persona-id", 3, SEPersonaVerdictEntryInvalidPersonaId),
            ("persona-id", True, SEPersonaVerdictEntryInvalidPersonaId),
            ("verdict", "great", SEPersonaVerdictEntryInvalidVerdict),
            ("verdict", "", SEPersonaVerdictEntryInvalidVerdict),
            ("verdict", 3, SEPersonaVerdictEntryInvalidVerdict),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            PersonaVerdictEntry.model_validate({**valid_data(), field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PersonaVerdictEntry.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        entry = PersonaVerdictEntry.model_validate(valid_data())
        assert entry.model_dump(mode="json", by_alias=True) == valid_data()
        assert PersonaVerdictEntry.model_validate(entry.model_dump(by_alias=True)) == entry
        assert PersonaVerdictEntry.model_validate_json(entry.model_dump_json(by_alias=True)) == entry

    def test_the_model_is_frozen(self) -> None:
        entry = PersonaVerdictEntry.model_validate(valid_data())
        with pytest.raises(ValidationError):
            entry.persona_id = "clerk"

    @pytest.mark.parametrize("exception", [SEPersonaVerdictEntryInvalidPersonaId, SEPersonaVerdictEntryInvalidVerdict])
    def test_each_exception_derives_from_the_model_base(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPersonaVerdictEntryException)
        assert issubclass(SEInvalidPersonaVerdictEntryException, SEInvalidModelException)
