from __future__ import annotations

from typing import Dict, List, Type, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.module.lifecycle.company.change.change import CompanyChange
from hscaffold.model.module.lifecycle.company.change.exception import (
    SECompanyChangeInvalidCurrent,
    SECompanyChangeInvalidFiles,
    SECompanyChangeInvalidKeys,
    SECompanyChangeInvalidOffered,
    SECompanyChangeInvalidSource,
    SEInvalidCompanyChangeException,
)

Values = Dict[str, Union[str, List[str]]]


class TestCompanyChange:
    @pytest.fixture
    def values(self) -> Values:
        return {
            "source": "https://github.com/acme/company.git",
            "current": "v1.2.0",
            "offered": "v1.3.0",
            "keys": ["orchestrator.max-agents", "rules.packs"],
            "files": ["CLAUDE.md", "agents/planner.md"],
        }

    def test_defaults(self) -> None:
        change = CompanyChange(source="https://github.com/acme/company.git", current="v1.2.0", offered="v1.3.0")
        assert change.keys == []
        assert change.files == []

    def test_full_valid_construction(self, values: Values) -> None:
        change = CompanyChange.model_validate(values)
        assert change.source == values["source"]
        assert change.current == "v1.2.0"
        assert change.offered == "v1.3.0"
        assert change.keys == values["keys"]
        assert change.files == values["files"]

    @pytest.mark.parametrize("field", ["keys", "files"])
    def test_none_becomes_the_default(self, values: Values, field: str) -> None:
        change = CompanyChange.model_validate({**values, field: None})
        assert getattr(change, field) == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("source", None, SECompanyChangeInvalidSource),
            ("source", "", SECompanyChangeInvalidSource),
            ("source", "   ", SECompanyChangeInvalidSource),
            ("source", 7, SECompanyChangeInvalidSource),
            ("current", None, SECompanyChangeInvalidCurrent),
            ("current", "  ", SECompanyChangeInvalidCurrent),
            ("current", True, SECompanyChangeInvalidCurrent),
            ("offered", None, SECompanyChangeInvalidOffered),
            ("offered", "", SECompanyChangeInvalidOffered),
            ("offered", 7, SECompanyChangeInvalidOffered),
            ("keys", "rules.packs", SECompanyChangeInvalidKeys),
            ("keys", [1], SECompanyChangeInvalidKeys),
            ("keys", [""], SECompanyChangeInvalidKeys),
            ("files", "CLAUDE.md", SECompanyChangeInvalidFiles),
            ("files", [1], SECompanyChangeInvalidFiles),
            ("files", [""], SECompanyChangeInvalidFiles),
        ],
    )
    def test_rejects_bad_values(
        self, values: Values, field: str, value: JsonValue, exception: Type[SEInvalidCompanyChangeException]
    ) -> None:
        with pytest.raises(exception):
            CompanyChange.model_validate({**values, field: value})

    @pytest.mark.parametrize("field", ["source", "current", "offered"])
    def test_a_text_is_stripped(self, values: Values, field: str) -> None:
        change = CompanyChange.model_validate({**values, field: "  v9.0.0  "})
        assert getattr(change, field) == "v9.0.0"

    @pytest.mark.parametrize(
        ("keys", "files", "empty"),
        [
            ([], [], True),
            (["rules.packs"], [], False),
            ([], ["CLAUDE.md"], False),
            (["rules.packs"], ["CLAUDE.md"], False),
        ],
    )
    def test_it_is_empty_when_no_key_and_no_file_changes(
        self, values: Values, keys: List[str], files: List[str], empty: bool
    ) -> None:
        change = CompanyChange.model_validate({**values, "keys": keys, "files": files})
        assert change.empty is empty

    def test_rejects_unknown_keys(self, values: Values) -> None:
        with pytest.raises(ValidationError):
            CompanyChange.model_validate({**values, "colour": "red"})

    def test_round_trip(self, values: Values) -> None:
        change = CompanyChange.model_validate(values)
        assert CompanyChange.model_validate(change.model_dump(mode="json")) == change

    def test_the_model_is_frozen(self, values: Values) -> None:
        change = CompanyChange.model_validate(values)
        with pytest.raises(ValidationError):
            change.offered = "v2.0.0"
