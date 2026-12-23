from __future__ import annotations

import hashlib
import json
from typing import Dict, List, Optional

import pytest

from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.model.module.adoption.capture.target.target import ApplicationTarget
from hscaffold.module.adoption.capture.plan.plan import ApplicationShotPlan


class TestApplicationShotPlan:
    FOLDER = "docs/specs/04-ux/screenshots"

    def _interface(self, name: str = "backoffice") -> InterfaceConfig:
        return InterfaceConfig.model_validate(
            {
                "name": name,
                "kind": "web",
                "devices": [
                    {"name": "mobile", "width-px": 390, "height-px": 844, "mobile": True},
                    {"name": "desktop", "width-px": 800, "height-px": 600},
                ],
                "themes": ["light", "dark"],
            }
        )

    def _target(
        self,
        screen: str = "Home",
        route: str = "/",
        state: str = "default",
        account: Optional[str] = None,
        interface: str = "backoffice",
    ) -> ApplicationTarget:
        return ApplicationTarget(screen=screen, route=route, state=state, account=account, interface=interface)

    def _shots(
        self,
        targets: List[ApplicationTarget],
        plan: Optional[ApplicationShotPlan] = None,
        folder: str = FOLDER,
    ) -> List[ApplicationShot]:
        planner = plan if plan else ApplicationShotPlan()
        return planner.shots(targets, [self._interface()], folder, CaptureConfig())

    def _paths(self, targets: List[ApplicationTarget], plan: Optional[ApplicationShotPlan] = None) -> List[str]:
        return [shot.path for shot in self._shots(targets, plan)]

    def test_each_target_has_one_shot_per_device_and_theme_in_order(self) -> None:
        targets = [self._target(), self._target(screen="Users", route="/users", state="empty")]
        shots = self._shots(targets)
        assert [(shot.screen, shot.state, shot.device, shot.theme) for shot in shots] == [
            (screen, state, device, theme)
            for screen, state in (("Home", "default"), ("Users", "empty"))
            for device in ("mobile", "desktop")
            for theme in ("light", "dark")
        ]

    def test_a_shot_carries_its_target_and_its_sources(self) -> None:
        target = self._target(screen="Users", route="/users", state="empty", account="admin")
        first = self._shots([target])[0]
        interface = self._interface()
        sources = ApplicationShotPlan().sources(target, interface.devices[0], "light", CaptureConfig())
        assert (first.screen, first.route, first.state, first.account, first.interface) == (
            "Users",
            "/users",
            "empty",
            "admin",
            "backoffice",
        )
        assert first.sources == sources

    @pytest.mark.parametrize(
        ("account", "expected"),
        [
            (None, "docs/shots/application/sign-in-wrong-password-mobile-light.png"),
            ("admin", "docs/shots/application/admin/sign-in-wrong-password-mobile-light.png"),
        ],
    )
    def test_a_path_names_the_account_folder_and_the_stems(self, account: Optional[str], expected: str) -> None:
        target = self._target(screen="Sign In", route="/sign-in", state="Wrong password", account=account)
        assert self._shots([target], folder="docs/shots")[0].path == expected

    def test_a_folder_ending_in_a_slash_gives_no_double_slash(self) -> None:
        shots = self._shots([self._target()], folder="docs/shots/")
        assert shots[0].path == "docs/shots/application/home-default-mobile-light.png"

    @pytest.mark.parametrize(
        ("screen", "device", "theme", "count"),
        [
            (None, None, None, 8),
            ("Home", None, None, 4),
            (None, "desktop", None, 4),
            (None, None, "dark", 4),
            ("Users", "mobile", "light", 1),
            ("home", None, None, 0),
            (None, "tablet", None, 0),
        ],
    )
    def test_the_filters_narrow_the_shots(
        self, screen: Optional[str], device: Optional[str], theme: Optional[str], count: int
    ) -> None:
        targets = [self._target(), self._target(screen="Users", route="/users")]
        shots = self._shots(targets, ApplicationShotPlan(screen=screen, device=device, theme=theme))
        assert len(shots) == count
        assert all(screen is None or shot.screen == screen for shot in shots)
        assert all(device is None or shot.device == device for shot in shots)
        assert all(theme is None or shot.theme == theme for shot in shots)

    def test_a_target_of_an_undeclared_interface_is_left_out(self) -> None:
        targets = [self._target(screen="Portal", interface="portal"), self._target()]
        assert {shot.screen for shot in self._shots(targets)} == {"Home"}

    def test_a_duplicate_path_keeps_the_first_shot(self) -> None:
        targets = [self._target(screen="Home", route="/"), self._target(screen="home", route="/home")]
        shots = self._shots(targets)
        assert len(shots) == 4
        assert {(shot.screen, shot.route) for shot in shots} == {("Home", "/")}

    def test_no_target_gives_no_shot(self) -> None:
        assert self._paths([]) == []

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("Home", "home"),
            ("Sign In", "sign-in"),
            ("/users/:id", "users-id"),
            ("  --A__b!!  ", "a-b"),
            ("Step 2 of 3", "step-2-of-3"),
            ("???", "screen"),
            ("", "screen"),
        ],
    )
    def test_a_stem_is_lowercased_and_dashed(self, name: str, expected: str) -> None:
        assert ApplicationShotPlan().stem(name) == expected

    def test_the_sources_are_the_digest_of_what_the_shot_comes_from(self) -> None:
        target = self._target(route="/users", state="empty", account="admin")
        device = self._interface().devices[1]
        capture = CaptureConfig()
        document: Dict[str, Optional[str]] = {
            "route": "/users",
            "state": "empty",
            "account": "admin",
            "interface": "backoffice",
            "theme": "dark",
            "locale": capture.locale,
            "timezone": capture.timezone,
            "clock": capture.clock,
        }
        text = json.dumps({**document, "device": device.model_dump(mode="json")}, sort_keys=True)
        expected = "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()
        assert ApplicationShotPlan().sources(target, device, "dark", capture) == expected
        assert ApplicationShotPlan().sources(target, device, "dark", capture) == expected

    @pytest.mark.parametrize(
        "changed",
        ["route", "state", "account", "device", "theme", "locale", "timezone", "clock"],
    )
    def test_the_sources_differ_when_one_input_changes(self, changed: str) -> None:
        other: Dict[str, str] = {
            "route": "/other",
            "state": "empty",
            "account": "admin",
            "theme": "dark",
            "locale": "fr-CA",
            "timezone": "Europe/Paris",
            "clock": "2027-02-01T10:00:00Z",
        }
        device = DeviceConfig.model_validate({"name": "desktop"})
        target = self._target()
        theme = "light"
        capture = CaptureConfig()
        plan = ApplicationShotPlan()
        before = plan.sources(target, device, theme, capture)
        match changed:
            case "route" | "state" | "account":
                target = self._target(**{changed: other[changed]})
            case "device":
                device = DeviceConfig.model_validate({"name": "desktop", "width-px": 1280, "height-px": 720})
            case "theme":
                theme = other[changed]
            case _:
                capture = CaptureConfig.model_validate({changed: other[changed]})
        assert plan.sources(target, device, theme, capture) != before
