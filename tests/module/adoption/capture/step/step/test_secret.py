from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.adoption.capture.step.step.helpers import (
    CREDENTIALS,
    LEAK_ROUTE,
    SCREENS,
    a_project,
    a_step,
    images,
    run,
)


class TestSecret:
    @pytest.mark.usefixtures("chromium")
    @pytest.mark.parametrize("leak", [False, True], ids=["success", "refused-page"])
    def test_no_password_or_token_is_printed_logged_or_written(
        self, tmp_path: Path, port: int, caplog: pytest.LogCaptureFixture, leak: bool
    ) -> None:
        caplog.set_level(logging.DEBUG)
        screens = {**SCREENS, LEAK_ROUTE: ["normal"]} if leak else SCREENS
        a_project(tmp_path, port, screens=screens, leak=leak)
        step, probe = a_step(tmp_path)
        run(step)
        assert step.exit_code == (ExitCode.FAILURE if leak else ExitCode.SUCCESS)
        assert images(tmp_path)
        assert caplog.records
        logged = caplog.text + "".join(record.getMessage() for record in caplog.records)
        written = [path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()]
        for secret in CREDENTIALS.values():
            assert secret not in probe.output.getvalue()
            assert secret not in logged
            assert not any(secret.encode("utf-8") in content for content in written)
