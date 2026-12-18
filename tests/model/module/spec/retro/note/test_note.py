from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.spec.retro.note.exception import (
    SERetroNoteInvalidSource,
    SERetroNoteInvalidText,
)
from hscaffold.model.module.spec.retro.note.note import RetroNote


class TestRetroNote:
    VALID: ClassVar[Dict[str, JsonValue]] = {"source": "UC-F4-07", "text": "The page names no actor."}

    def _with(self, **changes: JsonValue) -> Dict[str, JsonValue]:
        return {**self.VALID, **changes}

    def test_defaults(self) -> None:
        note = RetroNote.model_validate(self.VALID)

        assert note.source == "UC-F4-07"
        assert note.text == "The page names no actor."

    def test_full_valid_construction(self) -> None:
        note = RetroNote.model_validate({"source": "  BR-F4-04 ", "text": " first line\nsecond line\r\nthird  "})

        assert note.source == "BR-F4-04"
        assert note.text == "first line second line third"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises((SERetroNoteInvalidSource, SERetroNoteInvalidText)):
            RetroNote.model_validate({"source": None, "text": None})

    @pytest.mark.parametrize(
        ("values", "exception"),
        [
            ({"source": ""}, SERetroNoteInvalidSource),
            ({"source": "   "}, SERetroNoteInvalidSource),
            ({"source": True}, SERetroNoteInvalidSource),
            ({"source": 3}, SERetroNoteInvalidSource),
            ({"text": ""}, SERetroNoteInvalidText),
            ({"text": " \n "}, SERetroNoteInvalidText),
            ({"text": True}, SERetroNoteInvalidText),
            ({"text": 3}, SERetroNoteInvalidText),
        ],
    )
    def test_rejects_bad_values(self, values: Dict[str, JsonValue], exception: type) -> None:
        with pytest.raises(exception):
            RetroNote.model_validate(self._with(**values))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RetroNote.model_validate(self._with(colour="red"))

    def test_a_note_is_frozen(self) -> None:
        note = RetroNote.model_validate(self.VALID)

        with pytest.raises(ValidationError):
            note.text = "changed"

    def test_round_trip(self) -> None:
        note = RetroNote.model_validate(self.VALID)

        assert RetroNote.model_validate(note.model_dump()) == note
