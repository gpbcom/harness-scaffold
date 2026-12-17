from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.setup.interview.topic.option.exception import (
    SEInvalidTopicOptionException,
    SETopicOptionInvalidAddedBy,
    SETopicOptionInvalidLabel,
    SETopicOptionInvalidRecommended,
)
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption


class TestTopicOption:
    def test_defaults(self) -> None:
        option = TopicOption(label="Yes")

        assert option.recommended is False
        assert option.added_by is None

    def test_full_valid_construction(self) -> None:
        option = TopicOption.model_validate({"label": " Yes ", "recommended": True, "added-by": "python"})

        assert option.label == "Yes"
        assert option.recommended is True
        assert option.added_by == "python"

    def test_none_becomes_the_default(self) -> None:
        option = TopicOption.model_validate({"label": "Yes", "recommended": None, "added-by": None})

        assert option.recommended is False
        assert option.added_by is None

    @pytest.mark.parametrize(
        ("data", "error"),
        [
            ({"label": ""}, SETopicOptionInvalidLabel),
            ({"label": "   "}, SETopicOptionInvalidLabel),
            ({"label": 3}, SETopicOptionInvalidLabel),
            ({"label": "a" * 201}, SETopicOptionInvalidLabel),
            ({"label": "Yes", "recommended": "true"}, SETopicOptionInvalidRecommended),
            ({"label": "Yes", "recommended": 1}, SETopicOptionInvalidRecommended),
            ({"label": "Yes", "added-by": "Python"}, SETopicOptionInvalidAddedBy),
            ({"label": "Yes", "added-by": 4}, SETopicOptionInvalidAddedBy),
        ],
    )
    def test_rejects_bad_values(self, data: Dict[str, JsonValue], error: Type[SEInvalidTopicOptionException]) -> None:
        with pytest.raises(error):
            TopicOption.model_validate(data)

    def test_a_label_of_200_characters_is_accepted(self) -> None:
        assert len(TopicOption(label="a" * 200).label) == 200

    def test_a_bool_given_as_a_string_is_refused(self) -> None:
        with pytest.raises(SETopicOptionInvalidRecommended):
            TopicOption.model_validate({"label": "Yes", "recommended": "False"})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TopicOption.model_validate({"label": "Yes", "colour": "red"})

    def test_a_missing_label_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            TopicOption.model_validate({})

    def test_round_trip(self) -> None:
        option = TopicOption(label="Yes", recommended=True, added_by="python")

        dumped = option.model_dump(by_alias=True)

        assert dumped["added-by"] == "python"
        assert TopicOption.model_validate(dumped) == option
