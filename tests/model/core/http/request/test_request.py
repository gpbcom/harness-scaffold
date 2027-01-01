from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.http.enums import HttpMethod
from hscaffold.model.core.http.request.exception import (
    SEHttpRequestInvalidAddress,
    SEHttpRequestInvalidBody,
    SEHttpRequestInvalidHeaders,
    SEHttpRequestInvalidMethod,
    SEHttpRequestInvalidTimeoutS,
    SEHttpRequestInvalidTrustEnv,
    SEInvalidHttpRequestException,
)
from hscaffold.model.core.http.request.request import HttpRequest


class TestHttpRequest:
    SECRET: ClassVar[str] = "secret-token-123"
    ADDRESS: ClassVar[str] = "https://example.test/api"
    EXCEPTIONS: ClassVar[List[Type[SEInvalidHttpRequestException]]] = [
        SEHttpRequestInvalidAddress,
        SEHttpRequestInvalidBody,
        SEHttpRequestInvalidHeaders,
        SEHttpRequestInvalidMethod,
        SEHttpRequestInvalidTimeoutS,
        SEHttpRequestInvalidTrustEnv,
    ]

    def test_defaults(self) -> None:
        request = HttpRequest(method=HttpMethod.GET, address=self.ADDRESS)
        assert request.method is HttpMethod.GET
        assert request.address == self.ADDRESS
        assert request.headers == []
        assert request.body is None
        assert request.timeout_s == 30.0
        assert request.trust_env is False
        assert HttpRequest.TIMEOUT_S_MIN == 0.0
        assert HttpRequest.TIMEOUT_S_MAX == 3600.0

    def test_full_valid_construction(self) -> None:
        request = HttpRequest(
            method=HttpMethod.POST,
            address=self.ADDRESS,
            headers=[
                TextEntry(key="Authorization", value=self.SECRET),
                TextEntry(key="Accept", value="application/json"),
            ],
            body=b"payload",
            timeout_s=12.5,
            trust_env=True,
        )
        assert request.method is HttpMethod.POST
        assert request.address == self.ADDRESS
        assert request.headers == [
            TextEntry(key="Authorization", value=self.SECRET),
            TextEntry(key="Accept", value="application/json"),
        ]
        assert request.body == b"payload"
        assert request.timeout_s == 12.5
        assert request.trust_env is True

    def test_none_becomes_the_default(self) -> None:
        request = HttpRequest.model_validate(
            {
                "method": "get",
                "address": self.ADDRESS,
                "headers": None,
                "body": None,
                "timeout_s": None,
                "trust_env": None,
            }
        )
        assert request.headers == []
        assert request.body is None
        assert request.timeout_s == 30.0
        assert request.trust_env is False

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("method", "connect", SEHttpRequestInvalidMethod),
            ("method", "", SEHttpRequestInvalidMethod),
            ("method", 1, SEHttpRequestInvalidMethod),
            ("method", None, SEHttpRequestInvalidMethod),
            ("address", "", SEHttpRequestInvalidAddress),
            ("address", "   ", SEHttpRequestInvalidAddress),
            ("address", 1, SEHttpRequestInvalidAddress),
            ("address", None, SEHttpRequestInvalidAddress),
            ("headers", {"": "value"}, SEHttpRequestInvalidHeaders),
            ("headers", {"   ": "value"}, SEHttpRequestInvalidHeaders),
            ("headers", {1: "value"}, SEHttpRequestInvalidHeaders),
            ("headers", {"Accept": 1}, SEHttpRequestInvalidHeaders),
            ("headers", {"Accept": None}, SEHttpRequestInvalidHeaders),
            ("headers", [("Accept", "value")], SEHttpRequestInvalidHeaders),
            ("headers", "Accept: value", SEHttpRequestInvalidHeaders),
            ("headers", b"Accept: value", SEHttpRequestInvalidHeaders),
            ("headers", {"Accept": ["value"]}, SEHttpRequestInvalidHeaders),
            ("headers", {"Accept": "a", " Accept ": "b"}, SEHttpRequestInvalidHeaders),
            (
                "headers",
                [{"key": "Accept", "value": "a"}, {"key": "Accept", "value": "b"}],
                SEHttpRequestInvalidHeaders,
            ),
            ("headers", [TextEntry(key="Accept", value="a")] * 2, SEHttpRequestInvalidHeaders),
            (
                "headers",
                [TextEntry(key="Accept", value="a"), TextEntry(key=" Accept ", value="b")],
                SEHttpRequestInvalidHeaders,
            ),
            ("headers", [TextEntry(key="   ", value="value")], SEHttpRequestInvalidHeaders),
            ("headers", [{"key": "", "value": "value"}], SEHttpRequestInvalidHeaders),
            ("headers", [{"key": 1, "value": "value"}], SEHttpRequestInvalidHeaders),
            ("headers", [{"key": "Accept", "value": 1}], SEHttpRequestInvalidHeaders),
            ("headers", [{"key": "Accept"}], SEHttpRequestInvalidHeaders),
            ("headers", [{"key": "Accept", "value": "a", "colour": "blue"}], SEHttpRequestInvalidHeaders),
            ("body", "text", SEHttpRequestInvalidBody),
            ("body", 1, SEHttpRequestInvalidBody),
            ("timeout_s", True, SEHttpRequestInvalidTimeoutS),
            ("timeout_s", False, SEHttpRequestInvalidTimeoutS),
            ("timeout_s", 0, SEHttpRequestInvalidTimeoutS),
            ("timeout_s", -1.5, SEHttpRequestInvalidTimeoutS),
            ("timeout_s", 3600.1, SEHttpRequestInvalidTimeoutS),
            ("timeout_s", float("inf"), SEHttpRequestInvalidTimeoutS),
            ("timeout_s", float("nan"), SEHttpRequestInvalidTimeoutS),
            ("timeout_s", "30", SEHttpRequestInvalidTimeoutS),
            ("trust_env", 1, SEHttpRequestInvalidTrustEnv),
            ("trust_env", 0, SEHttpRequestInvalidTrustEnv),
            ("trust_env", "true", SEHttpRequestInvalidTrustEnv),
        ],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: Union[JsonValue, bytes, List[TextEntry]],
        exception: Type[SEInvalidHttpRequestException],
    ) -> None:
        values = {"method": "get", "address": self.ADDRESS, field: value}
        with pytest.raises(exception):
            HttpRequest.model_validate(values)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HttpRequest.model_validate({"method": "get", "address": self.ADDRESS, "colour": "blue"})

    def test_round_trip(self) -> None:
        request = HttpRequest(
            method=HttpMethod.PUT,
            address=self.ADDRESS,
            headers=[TextEntry(key="Accept", value="text/plain")],
            body=b"\x00\xff",
            timeout_s=5,
            trust_env=True,
        )
        assert HttpRequest.model_validate(request.model_dump()) == request

    @pytest.mark.parametrize(
        ("value", "method"),
        [
            ("GET", HttpMethod.GET),
            (" post ", HttpMethod.POST),
            ("Delete", HttpMethod.DELETE),
            ("head", HttpMethod.HEAD),
            ("\tPATCH\n", HttpMethod.PATCH),
            (HttpMethod.PUT, HttpMethod.PUT),
        ],
    )
    def test_a_method_in_any_case_becomes_the_member(self, value: str, method: HttpMethod) -> None:
        assert HttpRequest.model_validate({"method": value, "address": self.ADDRESS}).method is method

    def test_an_address_is_stripped_and_its_scheme_is_not_checked(self) -> None:
        assert HttpRequest(method=HttpMethod.GET, address="  ftp://example.test  ").address == "ftp://example.test"

    @pytest.mark.parametrize(
        ("value", "headers"),
        [
            ({}, []),
            ([], []),
            ({" Accept ": "text/plain"}, [TextEntry(key="Accept", value="text/plain")]),
            ({"X-Empty": ""}, [TextEntry(key="X-Empty", value="")]),
            ([{"key": " Accept ", "value": "text/plain"}], [TextEntry(key="Accept", value="text/plain")]),
            ([TextEntry(key=" Accept ", value="text/plain")], [TextEntry(key="Accept", value="text/plain")]),
        ],
    )
    def test_good_headers_are_kept_as_entries_with_stripped_names(
        self, value: Union[JsonValue, List[TextEntry]], headers: List[TextEntry]
    ) -> None:
        values = {"method": "get", "address": self.ADDRESS, "headers": value}
        assert HttpRequest.model_validate(values).headers == headers

    @pytest.mark.parametrize(
        "value",
        [
            {"X-Second": "2", "Accept": "text/plain", "Authorization": "token"},
            [
                TextEntry(key="X-Second", value="2"),
                TextEntry(key="Accept", value="text/plain"),
                TextEntry(key="Authorization", value="token"),
            ],
            [
                {"key": "X-Second", "value": "2"},
                {"key": "Accept", "value": "text/plain"},
                {"key": "Authorization", "value": "token"},
            ],
        ],
    )
    def test_headers_are_written_back_as_the_mapping_in_their_order(
        self, value: Union[Dict[str, str], List[TextEntry], List[Dict[str, str]]]
    ) -> None:
        request = HttpRequest.model_validate({"method": "get", "address": self.ADDRESS, "headers": value})
        expected = [("X-Second", "2"), ("Accept", "text/plain"), ("Authorization", "token")]
        assert [(entry.key, entry.value) for entry in request.headers] == expected
        assert list(request.model_dump()["headers"].items()) == expected
        assert list(request.model_dump(mode="json")["headers"].items()) == expected

    @pytest.mark.parametrize("value", [b"", b"payload"])
    def test_bytes_are_kept_as_the_body(self, value: bytes) -> None:
        assert HttpRequest(method=HttpMethod.POST, address=self.ADDRESS, body=value).body == value

    @pytest.mark.parametrize("value", [1, 0.001, 30.5, 3600, 3600.0])
    def test_a_timeout_within_its_bounds_is_kept_as_a_float(self, value: float) -> None:
        timeout_s = HttpRequest(method=HttpMethod.GET, address=self.ADDRESS, timeout_s=value).timeout_s
        assert timeout_s == value
        assert isinstance(timeout_s, float)

    @pytest.mark.parametrize("value", [True, False])
    def test_a_boolean_trust_env_is_kept(self, value: bool) -> None:
        assert HttpRequest(method=HttpMethod.GET, address=self.ADDRESS, trust_env=value).trust_env is value

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("address", [SECRET], SEHttpRequestInvalidAddress),
            ("address", SECRET.encode("utf-8"), SEHttpRequestInvalidAddress),
            ("headers", SECRET, SEHttpRequestInvalidHeaders),
            ("headers", {"": SECRET}, SEHttpRequestInvalidHeaders),
            ("headers", {"Authorization": SECRET.encode("utf-8")}, SEHttpRequestInvalidHeaders),
            ("headers", {"Authorization": [SECRET]}, SEHttpRequestInvalidHeaders),
            ("headers", [("Authorization", SECRET)], SEHttpRequestInvalidHeaders),
            ("headers", [{"key": "", "value": SECRET}], SEHttpRequestInvalidHeaders),
            ("headers", [{"key": "Authorization", "value": [SECRET]}], SEHttpRequestInvalidHeaders),
            ("headers", [TextEntry(key="Authorization", value=SECRET)] * 2, SEHttpRequestInvalidHeaders),
            ("body", SECRET, SEHttpRequestInvalidBody),
            ("body", [SECRET], SEHttpRequestInvalidBody),
        ],
    )
    def test_a_refusal_never_quotes_the_secret_value_given(
        self,
        field: str,
        value: Union[JsonValue, bytes, List[TextEntry]],
        exception: Type[SEInvalidHttpRequestException],
    ) -> None:
        values = {"method": "get", "address": self.ADDRESS, field: value}
        with pytest.raises(exception) as raised:
            HttpRequest.model_validate(values)
        assert self.SECRET not in raised.value.cause
        assert self.SECRET not in raised.value.action

    def test_the_model_is_frozen(self) -> None:
        request = HttpRequest(method=HttpMethod.GET, address=self.ADDRESS)
        with pytest.raises(ValidationError):
            request.address = "https://other.test"

    @pytest.mark.parametrize("exception", EXCEPTIONS)
    def test_each_http_request_exception_is_a_usage_error(self, exception: Type[SEInvalidHttpRequestException]) -> None:
        assert issubclass(exception, SEInvalidHttpRequestException)
        assert issubclass(exception, SEInvalidModelException)
        assert exception("Cause.", "Action.").exit_code is ExitCode.USAGE
