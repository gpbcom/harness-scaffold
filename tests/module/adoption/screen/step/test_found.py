from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.screen.step.step import ScreenStep
from hscaffold.module.adoption.step.registry.registry import AdoptStepRegistry
from tests.module.adoption.screen.step.helpers import (
    COVERAGE,
    INVENTORY,
    PAGES,
    ROUTES,
    a_step,
    run,
)


class TestScreenStepFound:
    @pytest.fixture
    def found(self, shop: Path) -> Tuple[ScreenInventory, str]:
        step, probe = a_step(shop)
        run(step)
        assert step.exit_code == ExitCode.SUCCESS
        assert step.inventory is not None
        data = json.loads((shop / INVENTORY).read_text(encoding="utf-8"))
        assert all(screen["proposed"] is True for screen in data["screens"])
        return ScreenInventory.model_validate(data), probe.output.getvalue()

    def line_of(self, route: str) -> int:
        lines: List[str] = PAGES.splitlines()
        return next(number for number, line in enumerate(lines, 1) if line.startswith(f'@app.get("{route}",'))

    def test_it_is_the_step_of_the_screen_stage(self) -> None:
        assert ScreenStep.STAGE == AdoptStage.SCREEN

    def test_the_registry_of_the_adoption_steps_finds_it(self) -> None:
        assert ScreenStep in AdoptStepRegistry().steps()

    def test_each_page_route_is_a_proposed_screen_with_its_file_line_and_state(
        self, found: Tuple[ScreenInventory, str]
    ) -> None:
        inventory, _ = found
        screens = {screen.route: screen for screen in inventory.from_routes()}
        assert sorted(screens) == sorted(ROUTES)
        for route, screen in screens.items():
            assert (screen.interface, screen.kind) == ("shop", InterfaceKind.WEB)
            assert (screen.file, screen.line, screen.pack) == ("pages.py", self.line_of(route), "python")
            assert screen.states == ["normal"]

    def test_a_page_reached_only_by_a_link_is_listed_apart_as_a_link_screen(
        self, found: Tuple[ScreenInventory, str]
    ) -> None:
        inventory, output = found
        assert [(screen.route, screen.origin) for screen in inventory.screens][len(ROUTES) :] == [
            ("/help", ScreenOrigin.LINK)
        ]
        assert inventory.screens[-1].file is None
        assert "/help" in output

    def test_a_state_that_cannot_be_reached_is_a_miss_with_its_cause_and_no_screen_is_invented(
        self, found: Tuple[ScreenInventory, str]
    ) -> None:
        inventory, output = found
        assert sorted(screen.route for screen in inventory.screens) == sorted([*ROUTES, "/help"])
        assert sorted((miss.route, miss.state or "") for miss in inventory.misses) == sorted(
            (route, "empty") for route in [*ROUTES, "/help"]
        )
        for miss in inventory.misses:
            assert miss.cause.startswith("SECaptureStateNotReachedError: ")
        assert "notreached" in "".join(output.split())

    def test_the_coverage_file_holds_a_proposed_row_per_route(
        self, shop: Path, found: Tuple[ScreenInventory, str]
    ) -> None:
        text = (shop / COVERAGE).read_text(encoding="utf-8")
        rows = [line for line in text.splitlines() if line.startswith("| screen |")]
        assert sorted(row.split("|")[2].strip() for row in rows) == sorted(f"{route} (Proposed)" for route in ROUTES)

    def test_two_runs_write_the_same_inventory_byte_for_byte(self, shop: Path) -> None:
        run(a_step(shop)[0])
        first = (shop / INVENTORY).read_bytes()
        (shop / INVENTORY).unlink()
        run(a_step(shop)[0])
        assert (shop / INVENTORY).read_bytes() == first
