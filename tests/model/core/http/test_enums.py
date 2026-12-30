from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.http.enums import HttpMethod


class TestEnums:
    @pytest.mark.parametrize(
        ("member", "value"),
        [
            (HttpMethod.DELETE, "delete"),
            (HttpMethod.GET, "get"),
            (HttpMethod.HEAD, "head"),
            (HttpMethod.PATCH, "patch"),
            (HttpMethod.POST, "post"),
            (HttpMethod.PUT, "put"),
        ],
    )
    def test_each_http_method_has_its_lower_case_value(self, member: HttpMethod, value: str) -> None:
        assert member.value == value
        assert HttpMethod(value) is member

    def test_the_http_method_has_six_members(self) -> None:
        assert len(list(HttpMethod)) == 6

    def test_every_value_is_unique(self) -> None:
        assert len(HttpMethod.__members__) == len({member.value for member in HttpMethod})

    def test_an_unknown_http_method_is_refused(self) -> None:
        with pytest.raises(ValueError, match="connect"):
            HttpMethod("connect")
