from __future__ import annotations

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.connection.page.info.info import LinearPageInfo
from hscaffold.model.extension.adapter.pm.linear.label.label import LinearLabel
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class TestLinearModel:
    def test_a_camel_case_key_and_a_field_name_both_validate(self) -> None:
        by_key = LinearPageInfo.model_validate({"hasNextPage": True, "endCursor": "abc"})
        by_name = LinearPageInfo.model_validate({"has_next_page": True, "end_cursor": "abc"})
        assert by_key == by_name
        assert by_key.has_next_page is True
        assert by_key.end_cursor == "abc"

    def test_a_model_is_dumped_with_camel_case_keys(self) -> None:
        info = LinearPageInfo(has_next_page=False, end_cursor="abc")
        assert info.model_dump() == {"hasNextPage": False, "endCursor": "abc"}

    def test_an_unknown_key_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            LinearLabel.model_validate({"id": "1", "name": "bug", "colour": "red"})

    def test_a_model_is_frozen(self) -> None:
        label = LinearLabel.model_validate({"id": "1", "name": "bug"})
        with pytest.raises(ValidationError):
            label.name = "other"

    def test_the_configuration_forbids_extra_keys_and_freezes(self) -> None:
        assert LinearModel.model_config["extra"] == "forbid"
        assert LinearModel.model_config["frozen"] is True
