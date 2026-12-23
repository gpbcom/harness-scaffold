from __future__ import annotations

from typing import List

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.module.adoption.screen.exception import SEScreenError
from hscaffold.module.adoption.screen.view.view import ScreenView
from tests.module.lifecycle.tty import TtyProbe

ROUTE_SCREEN = {
    "interface": "backoffice",
    "kind": "web",
    "route": "/orders",
    "origin": "route",
    "file": "src/web/pages.py",
    "line": 12,
    "pack": "python",
    "states": ["empty", "filled"],
}
LINK_SCREEN = {"interface": "backoffice", "kind": "web", "route": "/help-page", "origin": "link"}
MISSES = [
    {
        "interface": "backoffice",
        "route": "/admin",
        "state": "locked",
        "account": "tester-one",
        "cause": "The page answered 403.",
    },
    {"interface": "backoffice", "route": "/reports", "cause": "The capture timed out."},
]


def an_inventory(links: bool = True) -> ScreenInventory:
    screens = [ROUTE_SCREEN, LINK_SCREEN] if links else [ROUTE_SCREEN]
    return ScreenInventory.model_validate({"screens": screens, "misses": MISSES, "not-captured": ["kiosk-app"]})


def displayed(inventory: ScreenInventory) -> str:
    probe = TtyProbe()
    ScreenView(TerminalConsole(probe=probe)).display(inventory)
    return probe.output.getvalue()


def failed(output: List[str]) -> str:
    probe = TtyProbe()
    error = SEScreenError("The application did not start.", "Check the start command.")
    ScreenView(TerminalConsole(probe=probe)).failure(error, output)
    return probe.output.getvalue()


def line_with(text: str, part: str) -> str:
    return next(line for line in text.splitlines() if part in line)


class TestScreenView:
    def test_a_route_screen_is_listed_with_its_file_and_line_states_and_proposed(self) -> None:
        text = displayed(an_inventory())
        line = line_with(text, "src/web/pages.py:12")
        assert "/orders" in line
        assert "(Proposed)" in line
        assert "empty" in text
        assert "filled" in text

    def test_the_screens_found_by_links_have_a_heading_of_their_own(self) -> None:
        with_links = [line for line in displayed(an_inventory()).splitlines() if line.strip()]
        without = [line for line in displayed(an_inventory(links=False)).splitlines() if line.strip()]
        assert not any("/help-page" in line for line in without)
        assert len(with_links) >= len(without) + 2
        assert "src/web/pages.py" not in line_with("\n".join(with_links), "/help-page")

    def test_each_miss_is_not_reached_with_its_route_state_account_and_cause(self) -> None:
        text = displayed(an_inventory())
        first = line_with(text, "/admin")
        second = line_with(text, "/reports")
        for part in ("not reached", "locked", "tester-one", "The page answered 403."):
            assert part in first
        assert "not reached" in second
        assert "The capture timed out." in second
        assert "None" not in text

    def test_the_interfaces_not_captured_are_listed(self) -> None:
        assert "kiosk-app" in displayed(an_inventory())

    def test_the_sections_are_printed_in_order(self) -> None:
        text = displayed(an_inventory())
        positions = [text.index(part) for part in ("/orders", "/help-page", "/admin", "kiosk-app")]
        assert positions == sorted(positions)

    def test_no_interface_prints_its_text(self) -> None:
        probe = TtyProbe()
        ScreenView(TerminalConsole(probe=probe)).no_interface()
        assert ScreenView.NO_INTERFACE == "No graphical interface: no screen to find, nothing written."
        assert ScreenView.NO_INTERFACE in probe.output.getvalue()

    def test_a_failure_prints_the_message_the_action_and_then_the_output_lines(self) -> None:
        text = failed(["Booting the server.", "Port 8000 is already in use."])
        positions = [
            text.index(part)
            for part in (
                "The application did not start.",
                "Check the start command.",
                "Booting the server.",
                "Port 8000 is already in use.",
            )
        ]
        assert positions == sorted(positions)

    def test_a_failure_without_output_prints_the_message_and_the_action(self) -> None:
        text = failed([])
        assert "The application did not start." in text
        assert "Check the start command." in text
