from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.screen.miss.exception import (
    SEInvalidScreenMissException,
    SEScreenMissInvalidAccount,
    SEScreenMissInvalidCause,
    SEScreenMissInvalidInterface,
    SEScreenMissInvalidRoute,
    SEScreenMissInvalidState,
)
from hscaffold.model.module.adoption.screen.miss.miss import ScreenMiss


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"interface": "shop", "route": "/orders", "cause": "The page answered 500."}
    data.update(changes)
    return data


class TestScreenMiss:
    def test_defaults(self) -> None:
        miss = ScreenMiss.model_validate(a_data())
        assert miss.interface == "shop"
        assert miss.route == "/orders"
        assert miss.state is None
        assert miss.account is None
        assert miss.cause == "The page answered 500."

    def test_full_valid_construction(self) -> None:
        miss = ScreenMiss(interface=" shop ", route=" /orders ", state=" empty ", account=" admin ", cause=" No data. ")
        assert (miss.interface, miss.route, miss.state, miss.account, miss.cause) == (
            "shop",
            "/orders",
            "empty",
            "admin",
            "No data.",
        )

    def test_none_becomes_the_default(self) -> None:
        miss = ScreenMiss.model_validate(a_data(state=None, account=None))
        assert miss.state is None
        assert miss.account is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("interface", "", SEScreenMissInvalidInterface),
            ("interface", "   ", SEScreenMissInvalidInterface),
            ("interface", 3, SEScreenMissInvalidInterface),
            ("route", "", SEScreenMissInvalidRoute),
            ("route", "orders", SEScreenMissInvalidRoute),
            ("route", 3, SEScreenMissInvalidRoute),
            ("state", "", SEScreenMissInvalidState),
            ("state", "   ", SEScreenMissInvalidState),
            ("state", 3, SEScreenMissInvalidState),
            ("account", "", SEScreenMissInvalidAccount),
            ("account", "   ", SEScreenMissInvalidAccount),
            ("account", 3, SEScreenMissInvalidAccount),
            ("cause", "", SEScreenMissInvalidCause),
            ("cause", "   ", SEScreenMissInvalidCause),
            ("cause", 3, SEScreenMissInvalidCause),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ScreenMiss.model_validate(a_data(**{field: bad}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScreenMiss.model_validate(a_data(colour="red"))

    def test_round_trip(self) -> None:
        miss = ScreenMiss.model_validate(a_data(state="empty", account="admin"))
        assert ScreenMiss.model_validate(miss.model_dump(by_alias=True)) == miss
        assert ScreenMiss.model_validate_json(miss.model_dump_json(by_alias=True)) == miss

    @pytest.mark.parametrize("field", ["interface", "route", "cause"])
    def test_a_missing_required_key_is_refused(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError):
            ScreenMiss.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        miss = ScreenMiss.model_validate(a_data())
        with pytest.raises(ValidationError):
            miss.cause = "other"

    @pytest.mark.parametrize(
        "exception",
        [
            SEScreenMissInvalidAccount,
            SEScreenMissInvalidCause,
            SEScreenMissInvalidInterface,
            SEScreenMissInvalidRoute,
            SEScreenMissInvalidState,
        ],
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidScreenMissException]) -> None:
        assert issubclass(exception, SEInvalidScreenMissException)
        assert issubclass(SEInvalidScreenMissException, SEInvalidModelException)
