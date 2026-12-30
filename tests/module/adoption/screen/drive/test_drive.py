from __future__ import annotations

# Standard library imports
import asyncio
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Dict, Iterator, List, Optional, Sequence, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.extension.adapter.capture.exception import SECaptureDriverUnknownError, SECaptureUnavailableError
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.screen.drive.drive import ScreenDrive
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.adoption.screen.stand_in_capture import StandInCapture


class TestScreenDrive:
    BASE_URL = "http://127.0.0.1:8000"
    DRIVER_SOURCE = """from tests.module.adoption.screen.stand_in_capture import StandInCapture


class ThrownCapture(StandInCapture):
    built = []

    def __init__(self, requests, settings=None, screen=None, logger=None):
        super().__init__(requests, settings, screen, logger)
        ThrownCapture.built.append(self)
"""

    @pytest.fixture
    def base_url(self, tmp_path: Path) -> Iterator[str]:
        site = tmp_path / "site"
        site.mkdir()
        for name in ("users", "settings"):
            (site / name).write_text("<p>Page</p>", encoding="utf-8")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(site)))
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        yield f"http://127.0.0.1:{server.server_address[1]}"
        server.shutdown()
        server.server_close()
        thread.join()

    def a_gui(self, interface: Optional[Dict[str, JsonValue]] = None, **keys: JsonValue) -> GuiConfig:
        declared: Dict[str, JsonValue] = {"name": "shop", "kind": "web", **(interface or {})}
        return GuiConfig.model_validate({"interfaces": [declared], "states": ["normal", "empty"], **keys})

    def a_screen(self, route: str) -> FoundScreen:
        return FoundScreen(
            interface="shop",
            kind=InterfaceKind.WEB,
            route=route,
            origin=ScreenOrigin.ROUTE,
            file="pages.py",
            line=1,
            pack="python",
        )

    def a_drive(
        self, gui: GuiConfig, base_url: str, output: Path, capture: Type[Capture] = StandInCapture
    ) -> ScreenDrive:
        output.mkdir(exist_ok=True)
        return ScreenDrive(gui, gui.interfaces[0], base_url, output, capture=capture)

    def test_there_is_one_request_per_screen_and_state_screens_first(self, tmp_path: Path) -> None:
        gui = self.a_gui({"devices": ["tablet", "mobile"], "themes": ["dark", "light"]})
        output = tmp_path / "shots"
        screens = [self.a_screen("/users"), self.a_screen("/settings")]
        requests = self.a_drive(gui, self.BASE_URL, output).requests(screens)
        assert [(request.screen, request.state) for request in requests] == [
            ("/users", "normal"),
            ("/users", "empty"),
            ("/settings", "normal"),
            ("/settings", "empty"),
        ]
        assert [request.target for request in requests] == [f"{self.BASE_URL}{request.screen}" for request in requests]
        assert [request.output for request in requests] == [str(output / f"{index}.png") for index in range(4)]
        for request in requests:
            assert request.interface == "shop"
            assert request.kind == InterfaceKind.WEB
            assert request.origin == CaptureOrigin.APPLICATION
            assert request.device == gui.interfaces[0].devices[0]
            assert request.theme == "dark"

    @pytest.mark.parametrize(
        ("declared", "engine"), [({}, InterfaceEngine.BROWSER), ({"engine": "electron"}, InterfaceEngine.ELECTRON)]
    )
    def test_the_engine_is_the_one_of_the_interface_or_the_browser(
        self, tmp_path: Path, declared: Dict[str, JsonValue], engine: InterfaceEngine
    ) -> None:
        drive = self.a_drive(self.a_gui(declared), self.BASE_URL, tmp_path / "shots")
        assert drive.requests([self.a_screen("/users")])[0].engine == engine

    @pytest.mark.parametrize(
        "capture",
        [None, {"locale": "fr-CA", "timezone": "Europe/Paris", "clock": "2026-03-01T10:00:00Z", "timeout-s": 7}],
    )
    def test_the_capture_settings_are_those_of_gui_capture_or_the_defaults(
        self, tmp_path: Path, capture: Optional[Dict[str, JsonValue]]
    ) -> None:
        gui = self.a_gui() if capture is None else self.a_gui(capture=capture)
        expected = CaptureConfig.model_validate(capture or {})
        request = self.a_drive(gui, self.BASE_URL, tmp_path / "shots").requests([self.a_screen("/users")])[0]
        assert (request.locale, request.timezone, request.clock, request.timeout_s) == (
            expected.locale,
            expected.timezone,
            expected.clock,
            expected.timeout_s,
        )

    @pytest.mark.parametrize(("account", "accounts"), [("clerk", ["clerk"]), (None, [])])
    def test_a_reached_state_is_added_to_its_screen_and_another_is_a_miss_with_its_cause(
        self, tmp_path: Path, base_url: str, account: Optional[str], accounts: List[str]
    ) -> None:
        drive = self.a_drive(self.a_gui(), base_url, tmp_path / "shots")
        screens, misses = asyncio.run(drive.drive([self.a_screen("/users"), self.a_screen("/settings")], account))
        assert [(screen.route, screen.states, screen.accounts) for screen in screens] == [
            ("/users", ["normal"], accounts),
            ("/settings", ["normal"], accounts),
        ]
        assert [(miss.interface, miss.route, miss.state, miss.account) for miss in misses] == [
            ("shop", "/users", "empty", account),
            ("shop", "/settings", "empty", account),
        ]
        for miss in misses:
            assert miss.cause.startswith("SECaptureStateNotReachedError: ")

    def test_a_page_that_cannot_be_opened_is_a_miss_in_each_state_and_nothing_is_invented(
        self, tmp_path: Path, base_url: str
    ) -> None:
        drive = self.a_drive(self.a_gui(), base_url, tmp_path / "shots")
        screens, misses = asyncio.run(drive.drive([self.a_screen("/absent")], None))
        assert [(screen.route, screen.states) for screen in screens] == [("/absent", [])]
        assert [miss.state for miss in misses] == ["normal", "empty"]
        for miss in misses:
            assert miss.cause.startswith("SECaptureTargetUnreachableError: ")

    def test_an_unsupported_interface_gives_misses_that_say_not_captured(self, tmp_path: Path, base_url: str) -> None:
        drive = self.a_drive(self.a_gui({"kind": "desktop"}), base_url, tmp_path / "shots")
        screens, misses = asyncio.run(drive.drive([self.a_screen("/users")], None))
        assert [screen.states for screen in screens] == [[]]
        assert [miss.state for miss in misses] == ["normal", "empty"]
        for miss in misses:
            assert miss.cause.startswith("not captured: ")

    def test_a_capture_that_is_unavailable_is_raised(self, tmp_path: Path) -> None:
        def unavailable(requests: Sequence[CaptureRequest]) -> Capture:
            raise SECaptureUnavailableError("No browser found.", "Install it.")

        gui = self.a_gui()
        drive = ScreenDrive(gui, gui.interfaces[0], self.BASE_URL, tmp_path, capture=unavailable)
        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(drive.drive([self.a_screen("/users")], None))

    def test_without_a_capture_the_driver_named_by_gui_capture_driver_is_built_from_the_registry(
        self, tmp_path: Path, base_url: str, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        packages = tmp_path / "packages"
        packages.mkdir()
        monkeypatch.syspath_prepend(str(packages))
        module = f"{tmp_path.name}_thrown_capture"
        ThrowAwayPackage(packages, "thrown-capture").module(module, self.DRIVER_SOURCE).declare(
            RegistryKind.CAPTURE.group, "thrown", f"{module}:ThrownCapture"
        ).install()
        output = tmp_path / "shots"
        output.mkdir()
        gui = self.a_gui(capture={"driver": "thrown"})
        drive = ScreenDrive(gui, gui.interfaces[0], base_url, output, registry=Registry(paths=[str(packages)]))
        screen = self.a_screen("/users")
        try:
            screens, _ = asyncio.run(drive.drive([screen], None))
            built = sys.modules[module].ThrownCapture.built
        finally:
            sys.modules.pop(module, None)
        assert [found.states for found in screens] == [["normal"]]
        assert len(built) == 1
        assert built[0].requests == drive.requests([screen])
        assert built[0].settings == CaptureSettings(base_url=base_url)
        assert isinstance(built[0].screen, PrivacyScan)

    def test_an_unknown_driver_name_is_raised_before_any_capture(self, tmp_path: Path) -> None:
        output = tmp_path / "shots"
        output.mkdir()
        gui = self.a_gui(capture={"driver": "absent"})
        drive = ScreenDrive(gui, gui.interfaces[0], self.BASE_URL, output, registry=Registry(paths=[str(tmp_path)]))
        with pytest.raises(SECaptureDriverUnknownError):
            asyncio.run(drive.drive([self.a_screen("/users")], None))
        assert list(output.iterdir()) == []
