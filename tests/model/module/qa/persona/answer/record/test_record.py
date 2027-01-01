from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.qa.persona.answer.exception import (
    SEPersonaRecordInvalidUnknownKeys,
    SEPersonaRecordInvalidValue,
)
from hscaffold.model.module.qa.persona.answer.record.record import PersonaRecord


class TestPersonaRecord:
    def test_defaults(self) -> None:
        record = PersonaRecord()
        assert record.id is None
        assert record.unknown_keys == []
        assert record.model_dump() == {}

    def test_full_valid_construction(self) -> None:
        values: Dict[str, JsonValue] = {
            "id": "clerk",
            "spec-name": "Clerk",
            "spec-refs": ["U03"],
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "expert",
            "language": "en",
            "device": {"terminal": "xterm"},
            "vocabulary": ["stock"],
            "never-does": ["guess"],
            "habits": ["reads"],
            "priority": "high",
            "status": "draft",
        }
        record = PersonaRecord.model_validate(values)
        assert record.spec_name == "Clerk"
        assert record.never_does == ["guess"]
        assert record.unknown_keys == []
        assert record.model_dump() == values

    def test_none_becomes_the_default(self) -> None:
        record = PersonaRecord.model_validate({"id": None})
        assert record.id is None
        assert record.model_dump() == {"id": None}

    def test_rejects_bad_values(self) -> None:
        with pytest.raises(SEPersonaRecordInvalidValue):
            PersonaRecord.model_validate({"id": object()})
        with pytest.raises(SEPersonaRecordInvalidUnknownKeys):
            PersonaRecord.model_validate({7: "seven"})
        with pytest.raises(ValidationError):
            PersonaRecord.model_validate("a persona")

    def test_rejects_unknown_keys(self) -> None:
        record = PersonaRecord.model_validate({"id": "clerk", "colour": "blue", "unknown-keys": []})
        assert record.unknown_keys == ["colour", "unknown-keys"]
        assert record.model_dump() == {"id": "clerk", "colour": None, "unknown-keys": None}

    def test_a_second_spelling_of_a_key_is_unknown(self) -> None:
        record = PersonaRecord.model_validate({"spec-name": "Clerk", "spec_name": "Other"})
        assert record.spec_name == "Clerk"
        assert record.unknown_keys == ["spec_name"]

    def test_round_trip(self) -> None:
        record = PersonaRecord.model_validate({"spec_name": "Clerk", "colour": "blue"})
        assert PersonaRecord.model_validate(record.model_dump()) == record
