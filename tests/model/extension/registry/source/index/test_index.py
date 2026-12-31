from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.index.entry.exception import SEPackIndexEntryInvalidName
from hscaffold.model.extension.registry.source.index.exception import (
    SEInvalidPackIndexException,
    SEPackIndexDuplicateName,
    SEPackIndexInvalidPacks,
)
from hscaffold.model.extension.registry.source.index.index import PackIndex


class TestPackIndex:
    @pytest.fixture
    def packs(self) -> List[Dict[str, str]]:
        return [
            {"name": "zeta", "kind": "rule", "source": "https://example.com/zeta.git", "owner": "team"},
            {"name": "alpha", "kind": "agent", "source": "git@host:team/alpha.git", "owner": "team"},
        ]

    def test_defaults(self) -> None:
        assert PackIndex.model_validate({}).packs == []

    def test_full_valid_construction(self, packs: List[Dict[str, str]]) -> None:
        index = PackIndex.model_validate({"packs": packs})
        assert [entry.name for entry in index.packs] == ["zeta", "alpha"]

    def test_a_tuple_of_entries_is_accepted(self, packs: List[Dict[str, str]]) -> None:
        index = PackIndex.model_validate({"packs": tuple(packs)})
        assert [entry.name for entry in index.packs] == ["zeta", "alpha"]

    def test_none_becomes_the_default(self) -> None:
        assert PackIndex.model_validate({"packs": None}).packs == []

    @pytest.mark.parametrize("value", ["zeta", 7, True, {"name": "zeta"}])
    def test_rejects_bad_values(self, value: Union[str, int, bool, Dict[str, str]]) -> None:
        with pytest.raises(SEPackIndexInvalidPacks):
            PackIndex.model_validate({"packs": value})

    def test_a_refused_entry_raises_the_entry_exception(self, packs: List[Dict[str, str]]) -> None:
        packs[1]["name"] = "Not_Kebab"
        with pytest.raises(SEPackIndexEntryInvalidName):
            PackIndex.model_validate({"packs": packs})

    def test_two_entries_of_one_name_are_refused(self, packs: List[Dict[str, str]]) -> None:
        packs[1]["name"] = "zeta"
        with pytest.raises(SEPackIndexDuplicateName):
            PackIndex.model_validate({"packs": packs})

    @pytest.mark.parametrize("name", ["zeta", "alpha"])
    def test_find_returns_the_entry_of_a_name(self, packs: List[Dict[str, str]], name: str) -> None:
        index = PackIndex.model_validate({"packs": packs})
        found = index.find(name)
        assert found is not None
        assert found.name == name

    @pytest.mark.parametrize("name", ["beta", "Zeta", ""])
    def test_find_returns_none_for_an_unknown_name(self, packs: List[Dict[str, str]], name: str) -> None:
        assert PackIndex.model_validate({"packs": packs}).find(name) is None

    def test_the_index_file_is_named_hscaffold_index_yaml(self) -> None:
        assert PackIndex.FILE_NAME == "hscaffold-index.yaml"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackIndex.model_validate({"packs": [], "colour": "red"})

    def test_round_trip(self, packs: List[Dict[str, str]]) -> None:
        index = PackIndex.model_validate({"packs": packs})
        assert PackIndex.model_validate(index.model_dump()) == index

    def test_the_model_is_frozen(self) -> None:
        index = PackIndex.model_validate({})
        with pytest.raises(ValidationError):
            index.packs = []

    @pytest.mark.parametrize("exception", [SEPackIndexDuplicateName, SEPackIndexInvalidPacks])
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidPackIndexException]
    ) -> None:
        error = exception("Invalid packs: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackIndexException)
        assert isinstance(error, SEInvalidModelException)
        assert error.exit_code == ExitCode.USAGE
