from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.catalog.reason.exception import SEWatchReasonTextsInvalidText
from hscaffold.model.module.board.watch.catalog.reason.reason import WatchReasonTexts


def sentences(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {reason.value: f"The reason is {reason.value}." for reason in WatchReason}
    data.update({name.replace("_", "-"): value for name, value in changes.items()})
    return data


class TestWatchReasonTexts:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError) as raised:
            WatchReasonTexts.model_validate({})
        assert {error["loc"] for error in raised.value.errors()} == {(reason.value,) for reason in WatchReason}

    def test_full_valid_construction(self) -> None:
        texts = WatchReasonTexts.model_validate(sentences(draft="  It is a draft.  "))
        assert texts.draft == "It is a draft."
        assert texts.classifier_failed == "The reason is classifier-failed."
        assert texts.too_many_comments == "The reason is too-many-comments."

    @pytest.mark.parametrize("key", [reason.value for reason in WatchReason])
    def test_none_becomes_the_default(self, key: str) -> None:
        with pytest.raises(SEWatchReasonTextsInvalidText):
            WatchReasonTexts.model_validate({**sentences(), key: None})

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["A sentence."], {"text": "A sentence."}])
    @pytest.mark.parametrize("key", ["draft", "classifier-failed"])
    def test_rejects_bad_values(self, key: str, value: JsonValue) -> None:
        with pytest.raises(SEWatchReasonTextsInvalidText):
            WatchReasonTexts.model_validate({**sentences(), key: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            WatchReasonTexts.model_validate(sentences(bored="It is bored."))

    def test_round_trip(self) -> None:
        texts = WatchReasonTexts.model_validate(sentences())
        assert WatchReasonTexts.model_validate(texts.model_dump()) == texts
        dumped = texts.model_dump(mode="json", by_alias=True)
        assert dumped == sentences()
        assert WatchReasonTexts.model_validate(dumped) == texts

    def test_the_fields_are_also_taken_by_their_python_names(self) -> None:
        data = {name.replace("-", "_"): value for name, value in sentences().items()}
        assert WatchReasonTexts.model_validate(data) == WatchReasonTexts.model_validate(sentences())

    @pytest.mark.parametrize("reason", list(WatchReason))
    def test_the_text_of_every_reason_is_given(self, reason: WatchReason) -> None:
        texts = WatchReasonTexts.model_validate(sentences())
        assert texts.text(reason) == f"The reason is {reason.value}."

    def test_the_model_is_frozen(self) -> None:
        texts = WatchReasonTexts.model_validate(sentences())
        with pytest.raises(ValidationError):
            texts.draft = "Another sentence."
