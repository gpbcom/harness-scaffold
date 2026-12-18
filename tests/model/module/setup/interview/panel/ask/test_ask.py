from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.panel.ask.ask import PanelAsk
from hscaffold.model.module.setup.interview.panel.ask.exception import (
    SEInvalidPanelAskException,
    SEPanelAskInvalidRecordText,
    SEPanelAskInvalidRole,
    SEPanelAskInvalidTechnique,
    SEPanelAskInvalidTopicId,
    SEPanelAskNoAuthor,
)
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole


def an_ask() -> Dict[str, JsonValue]:
    return {"role": "architect", "topic-id": "TT-02", "record-text": "# Interview\n\nSome text.\n"}


class TestPanelAsk:
    def test_defaults(self) -> None:
        ask = PanelAsk.model_validate(an_ask())

        assert ask.role == PanelRole.ARCHITECT
        assert ask.technique is None
        assert ask.topic_id == "TT-02"
        assert ask.record_text == "# Interview\n\nSome text.\n"

    def test_full_valid_construction(self) -> None:
        ask = PanelAsk.model_validate(
            {"technique": " prfaq ", "topic-id": " TT-02 ", "record-text": "  kept as given\n"}
        )

        assert ask.role is None
        assert ask.technique == FacilitationTechnique.PRFAQ
        assert ask.topic_id == "TT-02"
        assert ask.record_text == "  kept as given\n"

    @pytest.mark.parametrize("field", ["role", "technique"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = an_ask()
        if field == "role":
            data["technique"] = "probe"
        data[field] = None

        assert getattr(PanelAsk.model_validate(data), field) is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("role", "wizard", SEPanelAskInvalidRole),
            ("role", 5, SEPanelAskInvalidRole),
            ("technique", "wizard", SEPanelAskInvalidTechnique),
            ("technique", True, SEPanelAskInvalidTechnique),
            ("topic-id", "", SEPanelAskInvalidTopicId),
            ("topic-id", "TT 02", SEPanelAskInvalidTopicId),
            ("topic-id", 5, SEPanelAskInvalidTopicId),
            ("topic-id", None, SEPanelAskInvalidTopicId),
            ("record-text", "", SEPanelAskInvalidRecordText),
            ("record-text", "  \n ", SEPanelAskInvalidRecordText),
            ("record-text", 5, SEPanelAskInvalidRecordText),
            ("record-text", None, SEPanelAskInvalidRecordText),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = an_ask()
        data[field] = value

        with pytest.raises(exception):
            PanelAsk.model_validate(data)

    def test_neither_a_role_nor_a_technique_is_refused(self) -> None:
        data = an_ask()
        del data["role"]

        with pytest.raises(SEPanelAskNoAuthor):
            PanelAsk.model_validate(data)

    def test_both_a_role_and_a_technique_are_refused(self) -> None:
        data = an_ask()
        data["technique"] = "probe"

        with pytest.raises(SEPanelAskNoAuthor):
            PanelAsk.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEPanelAskInvalidRecordText,
            SEPanelAskInvalidRole,
            SEPanelAskInvalidTechnique,
            SEPanelAskInvalidTopicId,
            SEPanelAskNoAuthor,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPanelAskException)
        assert issubclass(SEInvalidPanelAskException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = an_ask()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PanelAsk.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        ask = PanelAsk.model_validate(an_ask())

        with pytest.raises(ValidationError):
            ask.topic_id = "TT-03"

    def test_round_trip(self) -> None:
        ask = PanelAsk.model_validate(an_ask())

        dumped = ask.model_dump(mode="json")

        assert "record-text" in dumped
        assert PanelAsk.model_validate(dumped) == ask
