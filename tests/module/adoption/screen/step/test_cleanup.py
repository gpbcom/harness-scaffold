from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Sequence

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.extension.adapter.capture.exception import SECaptureUnavailableError
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from tests.module.adoption.screen.step.helpers import (
    a_command,
    a_gui,
    a_harness,
    a_recording_capture,
    a_step,
    an_adoption,
    is_stopped,
    run,
    snapshot,
)


class TestScreenStepCleanup:
    def capture_folders(self, root: Path, requests: List[CaptureRequest]) -> List[Path]:
        assert requests
        folders = sorted({Path(request.output).parent for request in requests})
        assert not any(folder.is_relative_to(root) for folder in folders)
        return folders

    def test_a_run_that_ends_leaves_no_process_and_no_capture_folder(
        self, shop: Path, port: int, child_port: int
    ) -> None:
        requests: List[CaptureRequest] = []
        step, _ = a_step(shop, capture=a_recording_capture(requests))
        run(step)
        assert step.exit_code == ExitCode.SUCCESS
        assert is_stopped(port)
        assert is_stopped(child_port)
        assert not any(folder.exists() for folder in self.capture_folders(shop, requests))

    def test_a_run_that_fails_while_driving_leaves_no_process_and_no_capture_folder(
        self, shop: Path, port: int, child_port: int
    ) -> None:
        requests: List[CaptureRequest] = []

        def unavailable(given: Sequence[CaptureRequest]) -> Capture:
            requests.extend(given)
            raise SECaptureUnavailableError("No browser found.", "Install it.")

        step, _ = a_step(shop, capture=unavailable)
        run(step)
        assert step.exit_code == ExitCode.USAGE
        assert is_stopped(port)
        assert is_stopped(child_port)
        assert not any(folder.exists() for folder in self.capture_folders(shop, requests))

    @pytest.mark.parametrize("script", ["serve.py", "never.py"])
    def test_the_files_of_the_project_are_unchanged(self, shop: Path, port: int, child_port: int, script: str) -> None:
        adopt = {**an_adoption(port, child_port), "start-timeout-s": 2}
        if script == "never.py":
            adopt["start-command"] = a_command(script)
        a_harness(shop, a_gui(adopt))
        before = snapshot(shop)
        step, _ = a_step(shop)
        run(step)
        assert step.exit_code == (ExitCode.SUCCESS if script == "serve.py" else ExitCode.FAILURE)
        assert snapshot(shop) == before
