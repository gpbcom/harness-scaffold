from __future__ import annotations

# Standard library imports
from itertools import permutations
from typing import List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.inventory.exception import (
    SEInvalidScreenInventoryException,
    SEScreenInventoryDuplicateScreen,
    SEScreenInventoryInvalidMisses,
    SEScreenInventoryInvalidNotCaptured,
    SEScreenInventoryInvalidScreens,
    SEScreenInventoryInvalidVersion,
)
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.adoption.screen.miss.miss import ScreenMiss


def a_link(route: str, interface: str = "shop") -> FoundScreen:
    return FoundScreen(interface=interface, kind=InterfaceKind.WEB, route=route, origin=ScreenOrigin.LINK)


def a_route(route: str, interface: str = "shop") -> FoundScreen:
    return FoundScreen(
        interface=interface,
        kind=InterfaceKind.WEB,
        route=route,
        origin=ScreenOrigin.ROUTE,
        file="src/routes.ts",
        line=3,
        pack="typescript",
    )


def a_miss(
    route: str = "/orders",
    interface: str = "shop",
    state: Optional[str] = None,
    account: Optional[str] = None,
    cause: str = "No data.",
) -> ScreenMiss:
    return ScreenMiss(interface=interface, route=route, state=state, account=account, cause=cause)


class TestScreenInventory:
    def test_defaults(self) -> None:
        inventory = ScreenInventory()
        assert inventory.version == ScreenInventory.VERSION_MIN == 1
        assert inventory.screens == []
        assert inventory.misses == []
        assert inventory.not_captured == []

    def test_full_valid_construction(self) -> None:
        screen = a_route("/orders")
        miss = a_miss()
        inventory = ScreenInventory(version=2, screens=[screen], misses=[miss], not_captured=["desk", "app", "desk"])
        assert inventory.version == 2
        assert inventory.screens == [screen]
        assert inventory.misses == [miss]
        assert inventory.not_captured == ["app", "desk"]

    def test_none_becomes_the_default(self) -> None:
        inventory = ScreenInventory.model_validate(
            {"version": None, "screens": None, "misses": None, "not-captured": None}
        )
        assert inventory == ScreenInventory()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("version", 0, SEScreenInventoryInvalidVersion),
            ("version", True, SEScreenInventoryInvalidVersion),
            ("version", "1", SEScreenInventoryInvalidVersion),
            ("screens", "screen", SEScreenInventoryInvalidScreens),
            ("screens", [3], SEScreenInventoryInvalidScreens),
            ("misses", "miss", SEScreenInventoryInvalidMisses),
            ("misses", [3], SEScreenInventoryInvalidMisses),
            ("not-captured", "desk", SEScreenInventoryInvalidNotCaptured),
            ("not-captured", [3], SEScreenInventoryInvalidNotCaptured),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ScreenInventory.model_validate({field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScreenInventory.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        inventory = ScreenInventory(
            screens=[a_route("/orders"), a_link("/about")], misses=[a_miss(state="empty")], not_captured=["desk"]
        )
        assert ScreenInventory.model_validate(inventory.model_dump(by_alias=True)) == inventory
        assert ScreenInventory.model_validate_json(inventory.model_dump_json(by_alias=True)) == inventory

    def test_not_captured_is_written_under_its_kebab_case_alias(self) -> None:
        dumped = ScreenInventory(not_captured=["desk"]).model_dump(by_alias=True)
        assert dumped["not-captured"] == ["desk"]
        assert "not_captured" not in dumped

    @pytest.mark.parametrize("second", [a_link("/orders"), a_route("/orders")])
    def test_a_duplicate_screen_is_refused(self, second: FoundScreen) -> None:
        with pytest.raises(SEScreenInventoryDuplicateScreen):
            ScreenInventory(screens=[a_route("/orders"), second])

    def test_the_same_route_in_two_interfaces_is_not_a_duplicate(self) -> None:
        inventory = ScreenInventory(screens=[a_link("/orders", "shop"), a_link("/orders", "admin")])
        assert len(inventory.screens) == 2

    def test_ordered_puts_routes_before_links_then_sorts_by_interface_and_route(self) -> None:
        expected = [a_route("/b", "admin"), a_route("/a"), a_route("/c"), a_link("/a", "admin"), a_link("/b")]
        for screens in permutations(expected):
            assert ScreenInventory(screens=list(screens)).ordered().screens == expected

    def test_ordered_sorts_the_misses(self) -> None:
        expected = [
            a_miss("/z", "admin"),
            a_miss("/a"),
            a_miss("/a", account="admin"),
            a_miss("/a", state="empty", cause="A."),
            a_miss("/a", state="empty", cause="B."),
        ]
        for misses in permutations(expected):
            assert ScreenInventory(misses=list(misses)).ordered().misses == expected

    def test_ordered_keeps_the_rest_and_does_not_change_the_original(self) -> None:
        screens: List[FoundScreen] = [a_link("/b"), a_route("/a")]
        inventory = ScreenInventory(version=2, screens=screens, not_captured=["desk"])
        ordered = inventory.ordered()
        assert (ordered.version, ordered.not_captured) == (2, ["desk"])
        assert inventory.screens == screens

    def test_screen_finds_a_screen_by_interface_and_route(self) -> None:
        wanted = a_link("/orders", "admin")
        inventory = ScreenInventory(screens=[a_link("/orders"), wanted])
        assert inventory.screen("admin", "/orders") == wanted

    @pytest.mark.parametrize(("interface", "route"), [("shop", "/absent"), ("desk", "/orders")])
    def test_screen_returns_none_when_no_screen_matches(self, interface: str, route: str) -> None:
        assert ScreenInventory(screens=[a_link("/orders")]).screen(interface, route) is None

    def test_from_routes_and_from_links_split_the_screens_by_origin_in_order(self) -> None:
        routes = [a_route("/a"), a_route("/c")]
        links = [a_link("/b"), a_link("/d")]
        inventory = ScreenInventory(screens=routes + links)
        assert inventory.from_routes() == routes
        assert inventory.from_links() == links

    def test_the_model_is_frozen(self) -> None:
        inventory = ScreenInventory()
        with pytest.raises(ValidationError):
            inventory.version = 2

    @pytest.mark.parametrize(
        "exception",
        [
            SEScreenInventoryDuplicateScreen,
            SEScreenInventoryInvalidMisses,
            SEScreenInventoryInvalidNotCaptured,
            SEScreenInventoryInvalidScreens,
            SEScreenInventoryInvalidVersion,
        ],
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidScreenInventoryException]) -> None:
        assert issubclass(exception, SEInvalidScreenInventoryException)
        assert issubclass(SEInvalidScreenInventoryException, SEInvalidModelException)
