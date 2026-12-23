from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.found.exception import (
    SEFoundScreenInvalidAccounts,
    SEFoundScreenInvalidFile,
    SEFoundScreenInvalidInterface,
    SEFoundScreenInvalidKind,
    SEFoundScreenInvalidLine,
    SEFoundScreenInvalidOrigin,
    SEFoundScreenInvalidPack,
    SEFoundScreenInvalidProposed,
    SEFoundScreenInvalidRoute,
    SEFoundScreenInvalidStates,
    SEFoundScreenNoSource,
    SEInvalidFoundScreenException,
)
from hscaffold.model.module.adoption.screen.found.found import FoundScreen


def a_link(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"interface": "shop", "kind": "web", "route": "/orders", "origin": "link"}
    data.update(changes)
    return data


def a_route(**changes: JsonValue) -> Dict[str, JsonValue]:
    data = a_link(origin="route", file="src/routes.ts", line=12, pack="typescript")
    data.update(changes)
    return data


class TestFoundScreen:
    def test_defaults(self) -> None:
        screen = FoundScreen.model_validate(a_link())
        assert screen.interface == "shop"
        assert screen.kind is InterfaceKind.WEB
        assert screen.route == "/orders"
        assert screen.origin is ScreenOrigin.LINK
        assert screen.file is None
        assert screen.line is None
        assert screen.pack is None
        assert screen.accounts == []
        assert screen.states == []
        assert screen.proposed is True

    def test_full_valid_construction(self) -> None:
        screen = FoundScreen(
            interface="shop",
            kind=InterfaceKind.MOBILE,
            route="/orders/:id",
            origin=ScreenOrigin.ROUTE,
            file="src/routes.ts",
            line=FoundScreen.LINE_MIN,
            pack="typescript",
            accounts=["admin"],
            states=["empty"],
            proposed=True,
        )
        assert screen.kind is InterfaceKind.MOBILE
        assert screen.origin is ScreenOrigin.ROUTE
        assert screen.file == "src/routes.ts"
        assert screen.line == 1
        assert screen.pack == "typescript"
        assert screen.accounts == ["admin"]
        assert screen.states == ["empty"]

    def test_none_becomes_the_default(self) -> None:
        screen = FoundScreen.model_validate(
            a_link(file=None, line=None, pack=None, accounts=None, states=None, proposed=None)
        )
        assert screen.file is None
        assert screen.line is None
        assert screen.pack is None
        assert screen.accounts == []
        assert screen.states == []
        assert screen.proposed is True

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("interface", "", SEFoundScreenInvalidInterface),
            ("interface", "   ", SEFoundScreenInvalidInterface),
            ("interface", 3, SEFoundScreenInvalidInterface),
            ("kind", "console", SEFoundScreenInvalidKind),
            ("kind", 3, SEFoundScreenInvalidKind),
            ("route", "", SEFoundScreenInvalidRoute),
            ("route", "orders", SEFoundScreenInvalidRoute),
            ("route", 3, SEFoundScreenInvalidRoute),
            ("origin", "guess", SEFoundScreenInvalidOrigin),
            ("origin", 3, SEFoundScreenInvalidOrigin),
            ("file", "", SEFoundScreenInvalidFile),
            ("file", "src\\routes.ts", SEFoundScreenInvalidFile),
            ("file", "/src/routes.ts", SEFoundScreenInvalidFile),
            ("file", "C:/src/routes.ts", SEFoundScreenInvalidFile),
            ("file", "../routes.ts", SEFoundScreenInvalidFile),
            ("file", "src/../../routes.ts", SEFoundScreenInvalidFile),
            ("file", 3, SEFoundScreenInvalidFile),
            ("line", 0, SEFoundScreenInvalidLine),
            ("line", -1, SEFoundScreenInvalidLine),
            ("line", True, SEFoundScreenInvalidLine),
            ("line", "12", SEFoundScreenInvalidLine),
            ("pack", "", SEFoundScreenInvalidPack),
            ("pack", "   ", SEFoundScreenInvalidPack),
            ("pack", 3, SEFoundScreenInvalidPack),
            ("accounts", "admin", SEFoundScreenInvalidAccounts),
            ("accounts", [3], SEFoundScreenInvalidAccounts),
            ("states", "empty", SEFoundScreenInvalidStates),
            ("states", [3], SEFoundScreenInvalidStates),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            FoundScreen.model_validate(a_route(**{field: bad}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FoundScreen.model_validate(a_link(colour="red"))

    def test_round_trip(self) -> None:
        screen = FoundScreen.model_validate(a_route(accounts=["admin"], states=["empty"]))
        assert FoundScreen.model_validate(screen.model_dump(by_alias=True)) == screen
        assert FoundScreen.model_validate_json(screen.model_dump_json(by_alias=True)) == screen

    @pytest.mark.parametrize("field", ["interface", "kind", "route", "origin"])
    def test_a_missing_required_key_is_refused(self, field: str) -> None:
        data = a_link()
        del data[field]
        with pytest.raises(ValidationError):
            FoundScreen.model_validate(data)

    def test_a_text_is_stripped(self) -> None:
        screen = FoundScreen.model_validate(a_route(interface=" shop ", route=" /orders ", pack=" typescript "))
        assert (screen.interface, screen.route, screen.pack) == ("shop", "/orders", "typescript")

    @pytest.mark.parametrize("field", ["file", "line", "pack"])
    def test_a_route_screen_without_its_source_is_refused(self, field: str) -> None:
        with pytest.raises(SEFoundScreenNoSource):
            FoundScreen.model_validate(a_route(**{field: None}))

    @pytest.mark.parametrize(("field", "value"), [("file", "src/routes.ts"), ("line", 12), ("pack", "typescript")])
    def test_a_link_screen_with_a_source_is_refused(self, field: str, value: JsonValue) -> None:
        with pytest.raises(SEFoundScreenNoSource):
            FoundScreen.model_validate(a_link(**{field: value}))

    def test_a_screen_that_is_not_proposed_is_refused(self) -> None:
        with pytest.raises(SEFoundScreenInvalidProposed):
            FoundScreen.model_validate(a_link(proposed=False))

    def test_accounts_and_states_are_sorted_and_unique(self) -> None:
        screen = FoundScreen.model_validate(
            a_link(accounts=["user", "admin", "user"], states=["full", "empty", "full"])
        )
        assert screen.accounts == ["admin", "user"]
        assert screen.states == ["empty", "full"]

    def test_with_state_adds_the_state_and_the_account_in_order(self) -> None:
        screen = FoundScreen.model_validate(a_link(accounts=["user"], states=["full"]))
        changed = screen.with_state("empty", "admin")
        assert changed.states == ["empty", "full"]
        assert changed.accounts == ["admin", "user"]
        assert screen.states == ["full"]
        assert screen.accounts == ["user"]

    def test_with_state_does_not_repeat_a_state_or_an_account(self) -> None:
        screen = FoundScreen.model_validate(a_link(accounts=["user"], states=["full"]))
        assert screen.with_state("full", "user") == screen

    def test_with_state_without_an_account_keeps_the_accounts(self) -> None:
        screen = FoundScreen.model_validate(a_link(accounts=["user"]))
        changed = screen.with_state("empty", None)
        assert changed.states == ["empty"]
        assert changed.accounts == ["user"]

    def test_the_model_is_frozen(self) -> None:
        screen = FoundScreen.model_validate(a_link())
        with pytest.raises(ValidationError):
            screen.route = "/other"

    @pytest.mark.parametrize(
        "exception",
        [
            SEFoundScreenInvalidAccounts,
            SEFoundScreenInvalidFile,
            SEFoundScreenInvalidInterface,
            SEFoundScreenInvalidKind,
            SEFoundScreenInvalidLine,
            SEFoundScreenInvalidOrigin,
            SEFoundScreenInvalidPack,
            SEFoundScreenInvalidProposed,
            SEFoundScreenInvalidRoute,
            SEFoundScreenInvalidStates,
            SEFoundScreenNoSource,
        ],
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidFoundScreenException]) -> None:
        assert issubclass(exception, SEInvalidFoundScreenException)
        assert issubclass(SEInvalidFoundScreenException, SEInvalidModelException)
