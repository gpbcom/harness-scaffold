from __future__ import annotations

from typing import List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.licence.exception import (
    SEInvalidPackLicenceException,
    SEPackLicenceInvalidText,
)
from hscaffold.model.extension.registry.source.licence.licence import PackLicence
from hscaffold.model.extension.registry.source.link.exception import SEPackLinkInvalidUrl

TERMS = "https://example.org/terms"


class TestPackLicence:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            PackLicence.model_validate({})

    def test_full_valid_construction(self) -> None:
        licence = PackLicence(text="  Apache-2.0 \n")
        assert licence.text == "Apache-2.0"
        assert licence.terms is None

    @pytest.mark.parametrize(
        "text",
        [
            "Apache-2.0",
            "MIT",
            "MIT OR Apache-2.0",
            "GPL-2.0+",
            "Apache-2.0 WITH LLVM-exception",
            "MIT AND BSD-3-Clause",
        ],
    )
    def test_an_spdx_identifier_or_expression_is_accepted_without_terms(self, text: str) -> None:
        licence = PackLicence(text=text)
        assert licence.text == text
        assert licence.terms is None

    def test_a_proprietary_licence_gives_the_url_of_its_terms(self) -> None:
        licence = PackLicence(text=f"proprietary {TERMS}")
        assert licence.text == f"proprietary {TERMS}"
        assert licence.terms == TERMS

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEPackLicenceInvalidText):
            PackLicence.model_validate({"text": None})

    @pytest.mark.parametrize(
        "value",
        [
            "",
            "   ",
            7,
            True,
            ["MIT"],
            "proprietary",
            "Proprietary",
            "PROPRIETARY",
            "not stated",
            "MIT Apache-2.0",
            "proprietary https://example.org/a b",
            "MIT or Apache-2.0",
            "MIT OR",
            "-MIT",
            "Apache_2.0",
            TERMS,
        ],
    )
    def test_rejects_bad_values(self, value: Union[str, int, bool, List[str]]) -> None:
        with pytest.raises(SEPackLicenceInvalidText):
            PackLicence.model_validate({"text": value})

    @pytest.mark.parametrize(
        "text",
        [
            "proprietary https://user:pw@example.org/terms",
            "proprietary ftp://example.org/terms",
            "proprietary https://",
            "proprietary see-the-file",
        ],
    )
    def test_a_proprietary_url_a_link_refuses_is_refused_from_the_link_error(self, text: str) -> None:
        with pytest.raises(SEPackLicenceInvalidText) as caught:
            PackLicence(text=text)
        assert isinstance(caught.value.__cause__, SEPackLinkInvalidUrl)

    def test_the_words_of_the_licence_are_named(self) -> None:
        assert PackLicence.PROPRIETARY == "proprietary"
        assert PackLicence.NOT_STATED == "not stated"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackLicence.model_validate({"text": "MIT", "colour": "red"})

    @pytest.mark.parametrize("text", ["MIT", f"proprietary {TERMS}"])
    def test_round_trip(self, text: str) -> None:
        licence = PackLicence(text=text)
        assert PackLicence.model_validate(licence.model_dump()) == licence

    def test_the_model_is_frozen(self) -> None:
        licence = PackLicence(text="MIT")
        with pytest.raises(ValidationError):
            licence.text = "Apache-2.0"

    @pytest.mark.parametrize("exception", [SEPackLicenceInvalidText])
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidPackLicenceException]
    ) -> None:
        error = exception("Invalid text: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackLicenceException)
        assert isinstance(error, SEInvalidModelException)
        assert error.exit_code == ExitCode.USAGE
