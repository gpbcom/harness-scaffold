from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Dict, Iterator, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureDriverUnknownError,
    SECaptureDriverUnloadableError,
)
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.spec.capture.driver.driver import CaptureDriver
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.spec.capture.stand_in_capture import StandInCapture


class TestCaptureDriver:
    STAND_IN_TARGET = "tests.module.spec.capture.stand_in_capture:StandInCapture"
    UNLOADABLE = ["broken", "missing", "not-a-capture", "no-version"]

    @pytest.fixture
    def site(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
        monkeypatch.syspath_prepend(str(tmp_path))
        yield tmp_path
        root = str(tmp_path.resolve())
        for name, module in list(sys.modules.items()):
            file = getattr(module, "__file__", None)
            if file and str(Path(file).resolve()).startswith(root):
                del sys.modules[name]

    @pytest.fixture
    def driver(self, site: Path) -> CaptureDriver:
        group = RegistryKind.CAPTURE.group
        prefix = site.name.replace("-", "_")
        ThrowAwayPackage(site, "capture-stand-in").declare(group, "stand-in", self.STAND_IN_TARGET).install()
        ThrowAwayPackage(site, "capture-broken").module(
            f"{prefix}_broken", "raise RuntimeError('cannot be imported')\n"
        ).declare(group, "broken", f"{prefix}_broken:Broken").declare(
            group, "missing", f"{prefix}_absent:Absent"
        ).install()
        ThrowAwayPackage(site, "capture-other").module(
            f"{prefix}_other",
            "class NotACapture:\n    INTERFACE_VERSION = '1'\n\n\nclass NoVersion:\n    pass\n",
        ).declare(group, "not-a-capture", f"{prefix}_other:NotACapture").declare(
            group, "no-version", f"{prefix}_other:NoVersion"
        ).install()
        return CaptureDriver(Registry(paths=[str(site)]))

    def test_the_key_the_default_and_the_extra_are_fixed(self) -> None:
        assert CaptureDriver.KEY == "gui.capture.driver"
        assert CaptureDriver.DEFAULT == "playwright"
        assert CaptureDriver.EXTRA == "harness-scaffold[gui]"

    def test_a_driver_without_a_registry_uses_its_own(self) -> None:
        assert isinstance(CaptureDriver().registry, Registry)

    @pytest.mark.parametrize(
        "section",
        [None, {}, {"capture": {}}, {"capture": {"driver": None}}],
        ids=["no-gui", "no-capture", "unset-driver", "null-driver"],
    )
    def test_the_default_driver_is_chosen_when_none_is_set(self, section: Optional[Dict[str, JsonValue]]) -> None:
        gui = None if section is None else GuiConfig.model_validate(section)
        assert CaptureDriver().chosen(gui) == "playwright"

    def test_the_set_driver_is_chosen(self) -> None:
        gui = GuiConfig.model_validate({"capture": {"driver": "stand-in"}})
        assert CaptureDriver().chosen(gui) == "stand-in"

    def test_installed_lists_the_registered_names_without_importing_them(
        self, driver: CaptureDriver, site: Path
    ) -> None:
        assert driver.installed() == ["broken", "missing", "no-version", "not-a-capture", "stand-in"]
        assert f"{site.name.replace('-', '_')}_broken" not in sys.modules

    def test_resolve_returns_the_registered_class(self, driver: CaptureDriver) -> None:
        assert driver.resolve("stand-in") is StandInCapture

    @pytest.mark.parametrize("operation", ["resolve", "describe"])
    def test_an_unknown_name_is_refused_with_the_key_the_drivers_and_the_hint(
        self, driver: CaptureDriver, operation: str
    ) -> None:
        with pytest.raises(SECaptureDriverUnknownError) as raised:
            getattr(driver, operation)("nowhere")
        for text in ["gui.capture.driver", "nowhere", *driver.installed()]:
            assert text in raised.value.cause
        assert driver.install_hint("nowhere") in raised.value.action

    def test_an_unknown_name_says_when_no_driver_is_installed(self, tmp_path: Path) -> None:
        with pytest.raises(SECaptureDriverUnknownError) as raised:
            CaptureDriver(Registry(paths=[str(tmp_path)])).resolve("playwright")
        assert "playwright" in raised.value.cause
        assert "none" in raised.value.cause.lower()
        assert "harness-scaffold[gui]" in raised.value.action

    @pytest.mark.parametrize(
        ("operation", "name"),
        [
            ("resolve", "broken"),
            ("resolve", "missing"),
            ("resolve", "not-a-capture"),
            ("resolve", "no-version"),
            ("describe", "broken"),
            ("describe", "missing"),
            ("describe", "no-version"),
        ],
    )
    def test_a_driver_that_cannot_be_loaded_is_refused_with_the_hint(
        self, driver: CaptureDriver, operation: str, name: str
    ) -> None:
        with pytest.raises(SECaptureDriverUnloadableError) as raised:
            getattr(driver, operation)(name)
        assert driver.install_hint(name) in raised.value.action

    @pytest.mark.parametrize(
        ("name", "hint"),
        [
            ("playwright", "harness-scaffold[gui]"),
            ("stand-in", "the package that registers 'stand-in' under hscaffold.captures"),
        ],
    )
    def test_the_install_hint_names_what_to_install(self, name: str, hint: str) -> None:
        assert CaptureDriver().install_hint(name) == hint

    def test_a_loadable_driver_has_no_problem(self, driver: CaptureDriver) -> None:
        assert driver.problem("stand-in") is None

    @pytest.mark.parametrize("name", ["nowhere", *UNLOADABLE])
    def test_the_problem_of_a_driver_holds_the_hint(self, driver: CaptureDriver, name: str) -> None:
        problem = driver.problem(name)
        assert problem is not None
        assert driver.install_hint(name) in problem

    def test_describe_gives_the_interface_version(self, driver: CaptureDriver) -> None:
        entry = driver.describe("stand-in")
        assert entry.name == "stand-in"
        assert entry.kind == RegistryKind.CAPTURE
        assert entry.package == "capture-stand-in"
        assert entry.interface_version == "1"
