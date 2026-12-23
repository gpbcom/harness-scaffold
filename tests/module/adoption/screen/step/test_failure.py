from __future__ import annotations

# Standard library imports
import json
import logging
from pathlib import Path
from typing import List, Sequence

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.screen.exception import SEScreenError, SEScreenStartTimeoutError
from hscaffold.module.adoption.screen.view.view import ScreenView
from tests.module.adoption.screen.step.helpers import (
    INVENTORY,
    ROUTES,
    a_command,
    a_gui,
    a_harness,
    a_project,
    a_step,
    an_account,
    an_adoption,
    flat,
    is_stopped,
    run,
)


class TestScreenStepFailure:
    SECRET = "s3cr3t-clerk-value"

    def test_an_account_without_a_secret_is_named_and_its_screens_are_not_reached(
        self, tmp_path: Path, port: int, child_port: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        a_project(tmp_path, child_port)
        accounts: List[JsonValue] = [an_account("clerk", "SHOP_CLERK"), an_account("auditor", "SHOP_AUDITOR_ABSENT")]
        a_harness(tmp_path, a_gui({**an_adoption(port, child_port), "accounts": accounts}))
        step, probe = a_step(tmp_path, environment={"SHOP_CLERK": self.SECRET})
        with caplog.at_level(logging.DEBUG):
            run(step)
        inventory = json.loads((tmp_path / INVENTORY).read_text(encoding="utf-8"))
        refused = [miss for miss in inventory["misses"] if miss.get("account") == "auditor"]
        assert sorted(miss["route"] for miss in refused) == sorted([*ROUTES, "/help"])
        assert {miss["cause"] for miss in refused} == {"sign-in failed: no credential found for the account"}
        assert [screen["accounts"] for screen in inventory["screens"]] == [["clerk"]] * len(inventory["screens"])
        assert "auditor" in flat(probe.output.getvalue())
        assert self.SECRET not in probe.output.getvalue()
        assert self.SECRET not in caplog.text
        for path in tmp_path.rglob("*"):
            if path.is_file():
                assert self.SECRET.encode("utf-8") not in path.read_bytes()

    def test_a_command_that_never_listens_fails_with_its_output_and_the_action_and_leaves_no_process(
        self, tmp_path: Path, port: int, child_port: int, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        a_project(tmp_path, child_port)
        adopt = {**an_adoption(port, child_port), "start-command": a_command("never.py"), "start-timeout-s": 2}
        a_harness(tmp_path, a_gui(adopt))
        failures: List[SEScreenError] = []
        printing = ScreenView.failure

        def record(view: ScreenView, error: SEScreenError, output: Sequence[str]) -> None:
            failures.append(error)
            printing(view, error, output)

        monkeypatch.setattr(ScreenView, "failure", record)
        step, probe = a_step(tmp_path)
        run(step)
        output = flat(probe.output.getvalue())
        assert step.exit_code == ExitCode.FAILURE
        assert [type(error) for error in failures] == [SEScreenStartTimeoutError]
        assert "never.py" in output
        assert flat("the application is still starting") in output
        assert flat(failures[0].action) in output
        assert step.inventory is None
        assert not (tmp_path / INVENTORY).exists()
        assert is_stopped(child_port)
