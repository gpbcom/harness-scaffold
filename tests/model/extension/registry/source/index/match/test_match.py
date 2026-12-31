from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.index.entry.entry import PackIndexEntry
from hscaffold.model.extension.registry.source.index.match.exception import (
    SEInvalidPackIndexMatchException,
    SEPackIndexMatchInvalidEntry,
    SEPackIndexMatchInvalidIndex,
)
from hscaffold.model.extension.registry.source.index.match.match import PackIndexMatch

INDEX = "https://example.com/index.git@v1"


class TestPackIndexMatch:
    @pytest.fixture
    def entry(self) -> Dict[str, str]:
        return {"name": "zeta", "kind": "rule", "source": "https://example.com/zeta.git", "owner": "team"}

    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            PackIndexMatch.model_validate({})

    def test_full_valid_construction(self, entry: Dict[str, str]) -> None:
        match = PackIndexMatch.model_validate({"entry": entry, "index": f"  {INDEX} \n"})
        assert match.entry == PackIndexEntry.model_validate(entry)
        assert match.index == INDEX

    def test_an_entry_model_is_accepted(self, entry: Dict[str, str]) -> None:
        model = PackIndexEntry.model_validate(entry)
        assert PackIndexMatch(entry=model, index=INDEX).entry == model

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("entry", SEPackIndexMatchInvalidEntry), ("index", SEPackIndexMatchInvalidIndex)],
    )
    def test_none_becomes_the_default(
        self, entry: Dict[str, str], field: str, exception: Type[SEInvalidPackIndexMatchException]
    ) -> None:
        values: Dict[str, Union[Dict[str, str], str, None]] = {"entry": entry, "index": INDEX}
        values[field] = None
        with pytest.raises(exception):
            PackIndexMatch.model_validate(values)

    @pytest.mark.parametrize(
        "value",
        [
            "zeta",
            7,
            True,
            [],
            {},
            {"name": "zeta"},
            {"name": "Not_Kebab", "kind": "rule", "source": "https://example.com/z.git", "owner": "team"},
            {"name": "zeta", "kind": "rule", "source": "https://example.com/z.git", "owner": "team", "colour": "red"},
        ],
    )
    def test_rejects_bad_values(self, value: Union[str, int, bool, List[str], Dict[str, str]]) -> None:
        with pytest.raises(SEPackIndexMatchInvalidEntry):
            PackIndexMatch.model_validate({"entry": value, "index": INDEX})

    @pytest.mark.parametrize(
        "value",
        ["", "   ", 7, True, "https://example.com/index.git", "https://example.com/in dex.git@v1"],
    )
    def test_an_index_that_is_not_a_url_and_a_tag_is_refused(
        self, entry: Dict[str, str], value: Union[str, int, bool]
    ) -> None:
        with pytest.raises(SEPackIndexMatchInvalidIndex):
            PackIndexMatch.model_validate({"entry": entry, "index": value})

    def test_rejects_unknown_keys(self, entry: Dict[str, str]) -> None:
        with pytest.raises(ValidationError):
            PackIndexMatch.model_validate({"entry": entry, "index": INDEX, "colour": "red"})

    def test_round_trip(self, entry: Dict[str, str]) -> None:
        match = PackIndexMatch.model_validate({"entry": entry, "index": INDEX})
        assert PackIndexMatch.model_validate(match.model_dump()) == match

    def test_the_model_is_frozen(self, entry: Dict[str, str]) -> None:
        match = PackIndexMatch.model_validate({"entry": entry, "index": INDEX})
        with pytest.raises(ValidationError):
            match.index = "https://example.com/other.git@v2"

    @pytest.mark.parametrize("exception", [SEPackIndexMatchInvalidEntry, SEPackIndexMatchInvalidIndex])
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidPackIndexMatchException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackIndexMatchException)
        assert isinstance(error, SEInvalidModelException)
        assert error.exit_code == ExitCode.USAGE
