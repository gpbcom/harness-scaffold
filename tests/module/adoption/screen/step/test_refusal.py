from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.screen.view.view import ScreenView
from tests.module.adoption.screen.step.helpers import (
    a_command,
    a_command_line_project,
    a_gui,
    a_harness,
    a_project,
    a_recording_capture,
    a_step,
    an_account,
    an_adoption,
    flat,
    run,
    snapshot,
)


class TestScreenStepRefusal:
    @pytest.mark.parametrize(
        ("declares", "gui"),
        [(False, None), (True, None), (True, {"interfaces": []})],
        ids=["no-harness-file", "no-gui", "no-interface"],
    )
    def test_a_project_without_a_graphical_interface_is_left_alone(
        self, tmp_path: Path, declares: bool, gui: Optional[Dict[str, JsonValue]]
    ) -> None:
        a_command_line_project(tmp_path)
        if declares:
            a_harness(tmp_path, gui)
        before = snapshot(tmp_path)
        requests: List[CaptureRequest] = []
        step, probe = a_step(tmp_path, capture=a_recording_capture(requests))
        run(step)
        assert step.exit_code == ExitCode.SUCCESS
        assert flat(ScreenView.NO_INTERFACE) in flat(probe.output.getvalue())
        assert step.inventory is None
        assert requests == []
        assert snapshot(tmp_path) == before
        assert not (tmp_path / "docs").exists()

    def refused(self, root: Path, adopt: Optional[Dict[str, JsonValue]]) -> str:
        a_harness(root, a_gui(adopt))
        before = snapshot(root)
        requests: List[CaptureRequest] = []
        step, probe = a_step(root, capture=a_recording_capture(requests))
        run(step)
        assert step.exit_code == ExitCode.USAGE
        assert step.inventory is None
        assert requests == []
        assert snapshot(root) == before
        assert not (root / "docs").exists()
        return probe.output.getvalue()

    @pytest.mark.parametrize("kind", [None, "real"])
    def test_an_account_that_is_not_marked_test_is_named_and_nothing_is_started(
        self, tmp_path: Path, port: int, child_port: int, kind: Optional[str]
    ) -> None:
        a_project(tmp_path, child_port)
        adopt: Dict[str, JsonValue] = {
            **an_adoption(port, child_port),
            "start-command": a_command("mark.py"),
            "start-timeout-s": 2,
            "accounts": [an_account("clerk", "SHOP_CLERK"), an_account("owner-live", "SHOP_OWNER", kind)],
        }
        assert "owner-live" in flat(self.refused(tmp_path, adopt))
        assert not (tmp_path / "started.txt").exists()

    @pytest.mark.parametrize("missing", ["start-command", "base-url", "adopt"])
    def test_a_missing_adoption_setting_is_a_usage_error(
        self, tmp_path: Path, port: int, child_port: int, missing: str
    ) -> None:
        a_project(tmp_path, child_port)
        adopt = an_adoption(port, child_port)
        adopt.pop(missing, None)
        output = self.refused(tmp_path, None if missing == "adopt" else adopt)
        assert output.strip()
