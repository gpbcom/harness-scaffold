from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path
from typing import Dict, Iterator, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.capture.capture import CaptureCheck
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.lifecycle.doctor.section.section import DoctorSection
from hscaffold.module.spec.capture.driver.driver import CaptureDriver
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, VERSION, held_registry
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe


class TestCaptureCheck:
    STAND_IN_TARGET = "tests.module.lifecycle.doctor.capture.stand_in_capture:StandInCapture"

    @pytest.fixture
    def site(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
        site = tmp_path / "capture-site"
        site.mkdir()
        monkeypatch.syspath_prepend(str(site))
        yield site
        root = str(site.resolve())
        for name, module in list(sys.modules.items()):
            file = getattr(module, "__file__", None)
            if file and str(Path(file).resolve()).startswith(root):
                del sys.modules[name]

    def _driver(self, site: Path, good: bool = True, broken: Optional[str] = "broken") -> CaptureDriver:
        group = RegistryKind.CAPTURE.group
        if good:
            ThrowAwayPackage(site, "capture-stand-in").declare(group, "stand-in", self.STAND_IN_TARGET).install()
        if broken is not None:
            module = f"{site.parent.name.replace('-', '_')}_{broken}"
            ThrowAwayPackage(site, "capture-broken").module(
                module, "raise RuntimeError('cannot be imported')\n"
            ).declare(group, broken, f"{module}:Broken").install()
        return CaptureDriver(Registry(paths=[str(site)]))

    def _gui(self, interfaces: List[Dict[str, JsonValue]], driver: str = "stand-in") -> GuiConfig:
        return GuiConfig.model_validate({"interfaces": interfaces, "capture": {"driver": driver}})

    def _web(self) -> List[Dict[str, JsonValue]]:
        return [{"name": "backoffice", "kind": "web"}]

    def _line(self, checks: List[DoctorCheck], subject: str) -> DoctorCheck:
        found = [check for check in checks if check.subject == subject]
        assert len(found) == 1, f"{subject}: {checks}"
        return found[0]

    def test_it_is_a_doctor_section_with_its_own_driver_when_none_is_given(self) -> None:
        check = CaptureCheck(self._gui(self._web()))
        assert isinstance(check, DoctorSection)
        assert isinstance(check.driver, CaptureDriver)

    def test_each_installed_driver_gets_one_line_of_the_capture_section(self, site: Path) -> None:
        checks = CaptureCheck(self._gui(self._web()), self._driver(site)).checks()
        assert [check.subject for check in checks] == ["broken", "stand-in"]
        assert {check.section for check in checks} == {CheckSection.CAPTURE}

    def test_a_good_driver_is_ok_and_shows_its_interface_version_and_package(self, site: Path) -> None:
        line = self._line(CaptureCheck(self._gui(self._web()), self._driver(site)).checks(), "stand-in")
        assert line.status == CheckStatus.OK
        assert line.detail == "interface 1, package capture-stand-in 1.0.0, contract passed"

    def test_an_unloadable_driver_fails_with_a_fix_naming_its_package(self, site: Path) -> None:
        line = self._line(CaptureCheck(self._gui(self._web()), self._driver(site)).checks(), "broken")
        assert line.status == CheckStatus.FAIL
        assert line.detail.startswith("contract not passed: ")
        assert line.fix == "Install the package that registers 'broken' under hscaffold.captures."

    def test_a_chosen_driver_no_package_registers_fails_on_the_key(self, site: Path) -> None:
        checks = CaptureCheck(self._gui(self._web(), "nowhere"), self._driver(site)).checks()
        line = self._line(checks, "gui.capture.driver")
        assert line.status == CheckStatus.FAIL
        assert line.section == CheckSection.CAPTURE
        for text in ["nowhere", "broken", "stand-in"]:
            assert text in line.detail
        assert line.fix == (
            "Install the package that registers 'nowhere' under hscaffold.captures, "
            "or set gui.capture.driver to an installed driver."
        )

    def test_a_chosen_driver_says_when_none_is_installed(self, site: Path) -> None:
        driver = self._driver(site, good=False, broken=None)
        checks = CaptureCheck(self._gui(self._web(), "nowhere"), driver).checks()
        assert [check.subject for check in checks] == ["gui.capture.driver"]
        assert "none" in checks[0].detail.lower()

    def test_an_unimportable_playwright_names_the_gui_extra(self, site: Path) -> None:
        gui = GuiConfig.model_validate({"interfaces": self._web()})
        checks = CaptureCheck(gui, self._driver(site, broken="playwright")).checks()
        assert self._line(checks, "playwright").fix == "Install harness-scaffold[gui]."
        line = self._line(checks, "gui.capture.driver")
        assert line.status == CheckStatus.FAIL
        assert line.fix == "Install harness-scaffold[gui], or set gui.capture.driver to an installed driver."

    @pytest.mark.parametrize(
        ("interface", "detail"),
        [
            ({"kind": "desktop", "engine": "native"}, "stand-in cannot capture the desktop interface on native"),
            ({"kind": "desktop"}, "stand-in cannot capture the desktop interface on no engine"),
            ({"kind": "mobile"}, "stand-in cannot capture the mobile interface on browser"),
            ({"kind": "web", "engine": "tauri"}, "stand-in cannot capture the web interface on tauri"),
        ],
        ids=["desktop-native", "desktop-no-engine", "mobile-no-engine", "web-tauri"],
    )
    def test_an_interface_the_chosen_driver_cannot_capture_warns(
        self, site: Path, interface: Dict[str, JsonValue], detail: str
    ) -> None:
        gui = self._gui([*self._web(), {"name": "till", **interface}])
        checks = CaptureCheck(gui, self._driver(site, broken=None)).checks()
        line = self._line(checks, "till")
        assert line.status == CheckStatus.WARN
        assert line.section == CheckSection.CAPTURE
        assert line.detail == detail
        assert [check.subject for check in checks] == ["stand-in", "till"]

    @pytest.mark.parametrize("engine", [None, "browser"], ids=["no-engine", "browser"])
    def test_an_interface_the_chosen_driver_fits_gets_no_line(self, site: Path, engine: Optional[str]) -> None:
        gui = self._gui([{"name": "backoffice", "kind": "web", "engine": engine}])
        checks = CaptureCheck(gui, self._driver(site, broken=None)).checks()
        assert [check.subject for check in checks] == ["stand-in"]

    @pytest.mark.parametrize(
        ("gui_yaml", "shown"),
        [("", False), ("gui:\n  interfaces:\n  - name: backoffice\n    kind: web\n", True)],
        ids=["no-gui", "declared-gui"],
    )
    def test_the_doctor_has_a_capture_section_only_for_a_declared_interface(
        self, healthy: ScopeRoots, site: Path, gui_yaml: str, shown: bool
    ) -> None:
        (healthy.project / "harness.yaml").write_text(HARNESS_YAML + gui_yaml, encoding="utf-8")
        lookup = FixedLookup(
            {"claude-code": EchoAdapter((), None, ())},
            healthy.project / "templates",
            held_registry(healthy.project.parent / "git-site"),
        )
        doctor = Doctor(
            healthy,
            VERSION,
            lookup=lookup,
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            git_host=False,
            capture=self._driver(site, broken=None),
        )
        diagnostic = asyncio.run(doctor.diagnose())
        sections = {check.section for check in diagnostic.checks}
        assert (CheckSection.CAPTURE in sections) is shown
        assert Doctor.SECTION_TITLES[CheckSection.CAPTURE] == "Capture"
