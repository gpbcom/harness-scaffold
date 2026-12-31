from __future__ import annotations

from typing import List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.link.exception import (
    SEInvalidPackLinkException,
    SEPackLinkInvalidUrl,
)
from hscaffold.model.extension.registry.source.link.link import PackLink

URL = "https://example.org/terms"


class TestPackLink:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            PackLink.model_validate({})

    @pytest.mark.parametrize(
        "url",
        [URL, "http://example.org", "https://example.org:8443/a/b?c=d#e", "https://example.org/a@b"],
    )
    def test_full_valid_construction(self, url: str) -> None:
        assert PackLink(url=url).url == url

    def test_a_url_is_stripped(self) -> None:
        assert PackLink(url=f"  {URL}\n").url == URL

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEPackLinkInvalidUrl):
            PackLink.model_validate({"url": None})

    @pytest.mark.parametrize("value", ["", "   ", 7, True, ["https://example.org"], "example.org"])
    def test_rejects_bad_values(self, value: Union[str, int, bool, List[str]]) -> None:
        with pytest.raises(SEPackLinkInvalidUrl):
            PackLink.model_validate({"url": value})

    @pytest.mark.parametrize(
        "url",
        ["ftp://example.org/x", "ssh://example.org/x", "file:///srv/terms", "javascript:alert(1)", "mailto:a@b.org"],
    )
    def test_a_scheme_other_than_http_or_https_is_refused(self, url: str) -> None:
        with pytest.raises(SEPackLinkInvalidUrl):
            PackLink(url=url)

    @pytest.mark.parametrize("url", ["https://example.org/a b", "https://exa mple.org", "https://example.org/a\tb"])
    def test_a_url_holding_whitespace_is_refused(self, url: str) -> None:
        with pytest.raises(SEPackLinkInvalidUrl):
            PackLink(url=url)

    @pytest.mark.parametrize("url", ["https://", "https:///terms", "http:/example.org"])
    def test_a_url_without_a_host_is_refused(self, url: str) -> None:
        with pytest.raises(SEPackLinkInvalidUrl):
            PackLink(url=url)

    @pytest.mark.parametrize(
        "url",
        ["https://user@example.org", "https://user:pw@example.org", "http://:pw@example.org/terms"],
    )
    def test_a_url_holding_a_user_name_or_a_password_is_refused(self, url: str) -> None:
        with pytest.raises(SEPackLinkInvalidUrl):
            PackLink(url=url)

    def test_the_schemes_are_http_and_https(self) -> None:
        assert PackLink.SCHEMES == ("http", "https")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackLink.model_validate({"url": URL, "colour": "red"})

    def test_round_trip(self) -> None:
        link = PackLink(url=URL)
        assert PackLink.model_validate(link.model_dump()) == link

    def test_the_model_is_frozen(self) -> None:
        link = PackLink(url=URL)
        with pytest.raises(ValidationError):
            link.url = "https://example.org/other"

    @pytest.mark.parametrize("exception", [SEPackLinkInvalidUrl])
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidPackLinkException]
    ) -> None:
        error = exception("Invalid url: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackLinkException)
        assert isinstance(error, SEInvalidModelException)
        assert error.exit_code == ExitCode.USAGE
