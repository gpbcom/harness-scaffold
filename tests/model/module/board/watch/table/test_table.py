from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.watch.table.exception import (
    SEInvalidWatchTableException,
    SEWatchTableInvalidClosed,
    SEWatchTableInvalidHeld,
    SEWatchTableInvalidReachable,
    SEWatchTableInvalidSetAside,
    SEWatchTableInvalidWatches,
)
from hscaffold.model.module.board.watch.table.table import WatchTable

WATCH: Dict[str, JsonValue] = {
    "number": 42,
    "url": "https://github.com/acme/shop/pull/42",
    "head": "feature/tickets",
    "base": "develop",
    "draft": False,
    "automerge": True,
    "checks": "success",
    "review": "approved",
    "merge": "will-merge",
    "read-at": "2026-12-29T09:00:12Z",
}


class TestWatchTable:
    def test_defaults(self) -> None:
        table = WatchTable()
        assert table.watches == []
        assert table.closed == []
        assert table.set_aside == []
        assert table.held == []
        assert table.reachable is True

    def test_full_valid_construction(self) -> None:
        table = WatchTable.model_validate(
            {
                "watches": [WATCH],
                "closed": [40, 41],
                "set-aside": [" 7.json "],
                "held": [" The host did not answer. "],
                "reachable": False,
            }
        )
        assert [watch.number for watch in table.watches] == [42]
        assert table.closed == [40, 41]
        assert table.set_aside == ["7.json"]
        assert table.held == ["The host did not answer."]
        assert table.reachable is False

    def test_the_field_names_are_accepted_as_well_as_the_aliases(self) -> None:
        assert WatchTable.model_validate({"set_aside": ["7.json"]}).set_aside == ["7.json"]

    @pytest.mark.parametrize(
        ("field", "default"),
        [("watches", []), ("closed", []), ("set-aside", []), ("held", []), ("reachable", True)],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        table = WatchTable.model_validate({field: None})
        assert getattr(table, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("watches", "42", SEWatchTableInvalidWatches),
            ("watches", [3], SEWatchTableInvalidWatches),
            ("closed", "42", SEWatchTableInvalidClosed),
            ("closed", 42, SEWatchTableInvalidClosed),
            ("closed", [True], SEWatchTableInvalidClosed),
            ("set-aside", "7.json", SEWatchTableInvalidSetAside),
            ("set-aside", [""], SEWatchTableInvalidSetAside),
            ("set-aside", [3], SEWatchTableInvalidSetAside),
            ("held", "a line", SEWatchTableInvalidHeld),
            ("held", ["  "], SEWatchTableInvalidHeld),
            ("held", [3], SEWatchTableInvalidHeld),
            ("reachable", "yes", SEWatchTableInvalidReachable),
            ("reachable", 1, SEWatchTableInvalidReachable),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            WatchTable.model_validate({field: value})
        assert isinstance(raised.value, SEInvalidWatchTableException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            WatchTable.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        table = WatchTable.model_validate({"watches": [WATCH], "closed": [40], "set-aside": ["7.json"]})
        dumped = table.model_dump(mode="json", by_alias=True)
        assert dumped["set-aside"] == ["7.json"]
        assert dumped["watches"][0]["read-at"]
        assert WatchTable.model_validate(dumped) == table
        assert WatchTable.model_validate_json(table.model_dump_json(by_alias=True)) == table

    def test_the_model_is_frozen(self) -> None:
        table = WatchTable()
        with pytest.raises(ValidationError):
            table.reachable = False  # type: ignore[misc]
