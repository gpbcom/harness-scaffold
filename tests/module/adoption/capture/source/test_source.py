from __future__ import annotations

import logging
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.module.adoption.capture.target.target import ApplicationTarget
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.module.adoption.capture.exception import SEAdoptionCaptureSourceError
from hscaffold.module.adoption.capture.source.source import CaptureSource
from hscaffold.module.adoption.screen.inventory.inventory import ScreenInventoryFile
from tests.module.adoption.screen.step.helpers import RETRO, a_harness, an_account


class TestCaptureSource:
    INTERFACES: ClassVar[List[JsonValue]] = [{"name": "shop", "kind": "web"}, {"name": "admin", "kind": "web"}]
    BASE_URL: ClassVar[str] = "http://127.0.0.1:3000"
    TOKEN: ClassVar[str] = "s3cr3t-t0ken-of-the-tester"

    @staticmethod
    def _gui(**sections: JsonValue) -> Dict[str, JsonValue]:
        return {"interfaces": TestCaptureSource.INTERFACES, **sections}

    @staticmethod
    def _adopt(*accounts: JsonValue) -> Dict[str, JsonValue]:
        return {"base-url": TestCaptureSource.BASE_URL, "accounts": list(accounts)}

    @staticmethod
    def _screen(
        route: str, states: List[str], interface: str = "shop", accounts: Optional[List[str]] = None
    ) -> FoundScreen:
        return FoundScreen.model_validate(
            {
                "interface": interface,
                "kind": "web",
                "route": route,
                "origin": "link",
                "states": states,
                "accounts": accounts or [],
            }
        )

    @staticmethod
    def _inventory(root: Path, *screens: FoundScreen) -> None:
        ScreenInventoryFile(root, RETRO).write(ScreenInventory(screens=list(screens)))

    @staticmethod
    def _target(route: str, state: str, account: Optional[str] = None, interface: str = "shop") -> ApplicationTarget:
        return ApplicationTarget(screen=route, route=route, state=state, account=account, interface=interface)

    def test_a_project_without_a_configuration_has_no_interface_and_no_target(self, tmp_path: Path) -> None:
        self._inventory(tmp_path, self._screen("/", ["normal"]))
        source = CaptureSource(tmp_path)

        assert source.interfaces() == []
        assert source.targets() == []

    @pytest.mark.parametrize("gui", [None, {}, {"interfaces": []}])
    def test_a_project_without_a_graphical_interface_has_no_target(
        self, tmp_path: Path, gui: Optional[Dict[str, JsonValue]]
    ) -> None:
        a_harness(tmp_path, gui)
        self._inventory(tmp_path, self._screen("/", ["normal"]))
        source = CaptureSource(tmp_path)

        assert source.interfaces() == []
        assert source.targets() == []

    def test_the_declared_interfaces_are_read_in_order(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())

        interfaces = CaptureSource(tmp_path).interfaces()

        assert interfaces == [InterfaceConfig.model_validate(item) for item in self.INTERFACES]

    def test_the_capture_settings_are_the_defaults_when_none_are_written(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())

        assert CaptureSource(tmp_path).settings() == CaptureConfig()

    def test_the_written_capture_settings_are_read(self, tmp_path: Path) -> None:
        written: Dict[str, JsonValue] = {"locale": "fr-FR", "timezone": "Europe/Paris", "timeout-s": 7}
        a_harness(tmp_path, self._gui(capture=written))

        assert CaptureSource(tmp_path).settings() == CaptureConfig.model_validate(written)

    def test_the_screenshots_folder_is_below_the_specifications_when_none_is_written(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())

        assert CaptureSource(tmp_path).folder() == "docs/specs/04-ux/screenshots"

    def test_the_written_screenshots_folder_is_read(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui(screenshots={"folder": "shots/of-the-shop"}))

        assert CaptureSource(tmp_path).folder() == "shots/of-the-shop"

    def test_each_account_is_given_with_its_kind_in_the_order_written(self, tmp_path: Path) -> None:
        accounts = [
            an_account("buyer", "BUYER_TOKEN"),
            an_account("nobody", "NOBODY_TOKEN", kind=None),
            an_account("owner", "OWNER_TOKEN", kind="real"),
        ]
        a_harness(tmp_path, self._gui(adopt=self._adopt(*accounts)))

        assert CaptureSource(tmp_path).accounts() == [("buyer", "test"), ("nobody", None), ("owner", "real")]

    def test_a_project_without_accounts_gives_none(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui(adopt=self._adopt()))

        assert CaptureSource(tmp_path).accounts() == []

    def test_the_base_url_of_the_application_is_read(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui(adopt=self._adopt()))

        assert CaptureSource(tmp_path).base_url() == self.BASE_URL

    def test_one_target_is_given_per_screen_and_state_in_inventory_order(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui(adopt=self._adopt(an_account("buyer", "BUYER_TOKEN"))))
        self._inventory(
            tmp_path,
            self._screen("/orders", ["empty", "normal"], accounts=["buyer"]),
            self._screen("/", ["normal"]),
            self._screen("/users", ["error"], interface="admin"),
        )

        assert CaptureSource(tmp_path).targets() == [
            self._target("/users", "error", interface="admin"),
            self._target("/", "normal"),
            self._target("/orders", "empty", account="buyer"),
            self._target("/orders", "normal", account="buyer"),
        ]

    def test_a_screen_reached_by_several_accounts_gives_one_target_per_state(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())
        self._inventory(tmp_path, self._screen("/orders", ["empty", "normal"], accounts=["buyer", "seller"]))

        targets = CaptureSource(tmp_path).targets()

        assert [(target.route, target.state) for target in targets] == [("/orders", "empty"), ("/orders", "normal")]
        assert all(target.account in ("buyer", "seller") for target in targets)

    def test_a_screen_with_no_state_reached_gives_no_target(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())
        self._inventory(tmp_path, self._screen("/broken", []))

        assert CaptureSource(tmp_path).targets() == []

    def test_a_project_without_an_inventory_has_no_target(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())

        assert CaptureSource(tmp_path).targets() == []

    @pytest.mark.parametrize(
        "content",
        ["gui: [unclosed\n", "gui: not-a-mapping\n"],
        ids=["not-yaml", "not-valid"],
    )
    @pytest.mark.parametrize("method", ["interfaces", "settings", "folder", "accounts", "base_url", "targets"])
    def test_an_unreadable_configuration_is_refused(
        self, tmp_path: Path, method: str, content: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / "harness.yaml").write_text(content, encoding="utf-8")
        source = CaptureSource(tmp_path)

        with pytest.raises(SEAdoptionCaptureSourceError):
            getattr(source, method)()

        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize(
        "content",
        [b"{unclosed", b'{"screens": "none"}', b"\xff\xfe\x00"],
        ids=["not-json", "not-valid", "not-utf-8"],
    )
    def test_an_unreadable_inventory_is_refused(self, tmp_path: Path, content: bytes) -> None:
        a_harness(tmp_path, self._gui())
        file = ScreenInventoryFile(tmp_path, RETRO).path
        file.parent.mkdir(parents=True)
        file.write_bytes(content)

        with pytest.raises(SEAdoptionCaptureSourceError):
            CaptureSource(tmp_path).targets()

    def test_no_credential_value_is_ever_returned_or_logged(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        monkeypatch.setenv("BUYER_TOKEN", self.TOKEN)
        a_harness(tmp_path, self._gui(adopt=self._adopt(an_account("buyer", "BUYER_TOKEN"))))
        self._inventory(tmp_path, self._screen("/", ["normal"], accounts=["buyer"]))
        source = CaptureSource(tmp_path)

        returned = [
            source.interfaces(),
            source.settings(),
            source.folder(),
            source.accounts(),
            source.base_url(),
            source.targets(),
        ]

        assert source.accounts() == [("buyer", "test")]
        assert self.TOKEN not in repr(returned)
        assert self.TOKEN not in caplog.text
