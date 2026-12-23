from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Tuple

# Third-party imports
import psutil
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.adoption.capture.step.step.helpers import (
    LEAK_ROUTE,
    MISSING_ROUTE,
    SCREENS,
    a_project,
    a_step,
    cancel_at_the_first_screenshot,
    entries,
    expected_shots,
    flat,
    images,
    is_stopped,
    run,
    staging_files,
    survivors,
    watched_processes,
)


class TestCleanup:
    def assert_nothing_remains(self, seen: Dict[int, Tuple[psutil.Process, str]], port: int, root: Path) -> None:
        descriptions = [description for _, description in seen.values()]
        assert any(str(port) in description for description in descriptions)
        assert any("chrom" in description or "headless" in description for description in descriptions)
        assert survivors([process for process, _ in seen.values()]) == []
        assert is_stopped(port)
        assert staging_files(root) == []

    @pytest.mark.usefixtures("chromium")
    @pytest.mark.parametrize("leak", [False, True], ids=["success", "failure"])
    def test_a_run_that_ends_leaves_no_process_and_no_staging_file(self, tmp_path: Path, port: int, leak: bool) -> None:
        screens = {**SCREENS, LEAK_ROUTE: ["normal"]} if leak else SCREENS
        a_project(tmp_path, port, screens=screens, leak=leak)
        step, _ = a_step(tmp_path)
        with watched_processes() as seen:
            run(step)
        assert step.exit_code == (ExitCode.FAILURE if leak else ExitCode.SUCCESS)
        self.assert_nothing_remains(seen, port, tmp_path)

    @pytest.mark.usefixtures("chromium")
    def test_a_cancelled_run_leaves_no_process_and_no_staging_file(self, tmp_path: Path, port: int) -> None:
        a_project(tmp_path, port)
        step, _ = a_step(tmp_path)
        with watched_processes() as seen:
            cancelled = cancel_at_the_first_screenshot(step, tmp_path)
        assert cancelled
        assert len(images(tmp_path)) < len(expected_shots(SCREENS))
        self.assert_nothing_remains(seen, port, tmp_path)

    @pytest.mark.usefixtures("chromium")
    def test_a_route_that_answers_404_is_listed_not_reached_and_no_screen_is_invented(
        self, tmp_path: Path, port: int
    ) -> None:
        screens = {**SCREENS, MISSING_ROUTE: ["normal"]}
        a_project(tmp_path, port, screens=screens)
        step, probe = a_step(tmp_path)
        run(step)
        assert step.exit_code == ExitCode.SUCCESS
        missed = [result for result in step.results if str(result.outcome) == "not-reached"]
        assert len(missed) == len(expected_shots({MISSING_ROUTE: ["normal"]}))
        assert {result.route for result in missed} == {MISSING_ROUTE}
        assert all("404" in str(result.cause) for result in missed)
        output = flat(probe.output.getvalue())
        assert "notreached" in output
        assert "404" in output
        assert {result.route for result in step.results} == set(screens)
        assert {row["route"] for row in entries(tmp_path)} == set(SCREENS)
        assert len(images(tmp_path)) == len(expected_shots(SCREENS))
        assert staging_files(tmp_path) == []
