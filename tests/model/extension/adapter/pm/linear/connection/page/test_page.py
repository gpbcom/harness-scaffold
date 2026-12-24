from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.connection.exception import (
    SEInvalidLinearConnectionException,
    SELinearConnectionInvalidNodes,
)
from hscaffold.model.extension.adapter.pm.linear.connection.page.exception import (
    SEInvalidLinearPageException,
    SELinearPageInvalidPageInfo,
)
from hscaffold.model.extension.adapter.pm.linear.connection.page.info.info import LinearPageInfo
from hscaffold.model.extension.adapter.pm.linear.connection.page.page import LinearPage
from hscaffold.model.extension.adapter.pm.linear.label.label import LinearLabel

VALID = {"nodes": [{"id": "label-1", "name": "bug"}], "pageInfo": {"hasNextPage": True, "endCursor": "abc"}}


class TestLinearPage:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                LinearPage[LinearLabel].model_validate(data)

    def test_full_valid_construction(self) -> None:
        page = LinearPage[LinearLabel].model_validate(VALID)
        assert page.nodes == [LinearLabel(id="label-1", name="bug")]
        assert page.page_info == LinearPageInfo(has_next_page=True, end_cursor="abc")
        by_name = LinearPage[LinearLabel](
            nodes=[LinearLabel(id="label-1", name="bug")],
            page_info=LinearPageInfo(has_next_page=True, end_cursor="abc"),
        )
        assert by_name == page

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearPageInvalidPageInfo):
            LinearPage[LinearLabel].model_validate({**VALID, "pageInfo": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pageInfo", None, SELinearPageInvalidPageInfo),
            ("pageInfo", "abc", SELinearPageInvalidPageInfo),
            ("pageInfo", 3, SELinearPageInvalidPageInfo),
            ("pageInfo", True, SELinearPageInvalidPageInfo),
            ("pageInfo", [], SELinearPageInvalidPageInfo),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearPage[LinearLabel].model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearPageException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_the_inherited_nodes_are_refused_when_not_a_list(self) -> None:
        with pytest.raises(SELinearConnectionInvalidNodes):
            LinearPage[LinearLabel].model_validate({**VALID, "nodes": None})

    def test_a_page_exception_is_a_connection_exception(self) -> None:
        assert issubclass(SEInvalidLinearPageException, SEInvalidLinearConnectionException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearPageException, ValidationError)):
            LinearPage[LinearLabel].model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        page = LinearPage[LinearLabel].model_validate(VALID)
        assert set(page.model_dump()) == {"nodes", "pageInfo"}
        assert page.model_dump() == VALID
        assert LinearPage[LinearLabel].model_validate(page.model_dump()) == page
        assert LinearPage[LinearLabel].model_validate_json(page.model_dump_json()) == page

    def test_the_model_is_frozen(self) -> None:
        page = LinearPage[LinearLabel].model_validate(VALID)
        with pytest.raises(ValidationError):
            page.page_info = LinearPageInfo(has_next_page=False)
