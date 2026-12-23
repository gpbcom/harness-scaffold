from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.adoption.capture.step.step.helpers import (
    LEAK_ROUTE,
    LEAKED,
    MARKER,
    a_gui,
    a_harness,
    a_marking_command,
    a_project,
    a_step,
    an_account,
    an_adoption,
    entries,
    expected_shots,
    flat,
    images,
    is_stopped,
    run,
    snapshot,
    staging_files,
    watched_processes,
)


class TestRefusal:
    @pytest.mark.parametrize("kind", ["real", None])
    def test_an_account_that_is_not_a_test_one_is_named_and_nothing_is_started(
        self, tmp_path: Path, port: int, kind: Optional[str]
    ) -> None:
        a_project(tmp_path, port)
        accounts = [
            an_account("clerk", "SHOP_CLERK_PASSWORD"),
            an_account("owner-live", "SHOP_AUDITOR_TOKEN", kind),
        ]
        a_harness(tmp_path, a_gui(an_adoption(port, command=a_marking_command(), accounts=accounts)))
        before = snapshot(tmp_path)
        step, probe = a_step(tmp_path)
        with watched_processes() as seen:
            run(step)
        assert step.exit_code == ExitCode.USAGE
        assert "owner-live" in flat(probe.output.getvalue())
        assert step.results == []
        assert not (tmp_path / MARKER).exists()
        assert is_stopped(port, 1)
        assert not seen
        assert snapshot(tmp_path) == before

    @pytest.mark.usefixtures("chromium")
    def test_a_page_with_a_real_address_saves_no_image_and_is_named_with_its_text_and_account(
        self, tmp_path: Path, port: int
    ) -> None:
        screens = {"/": ["normal"], LEAK_ROUTE: ["normal"], "/users/": ["normal"]}
        a_project(tmp_path, port, screens=screens, leak=True)
        step, probe = a_step(tmp_path)
        run(step)
        assert step.exit_code == ExitCode.FAILURE
        refused = [result for result in step.results if str(result.outcome) == "refused"]
        assert [result.route for result in refused] == [LEAK_ROUTE]
        output = flat(probe.output.getvalue())
        assert LEAK_ROUTE in output
        assert LEAKED in output
        assert "Account:clerk" in output
        rows = entries(tmp_path)
        kept = expected_shots({"/": ["normal"]})
        assert {(row["route"], row["state"], row["device"], row["theme"]) for row in rows} == kept
        assert sorted(tmp_path / str(row["path"]) for row in rows) == images(tmp_path)
        assert len(step.results) == len(expected_shots(screens))
        assert staging_files(tmp_path) == []
