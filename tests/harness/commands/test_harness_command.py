"""A harness command logs to stderr only, at the level HS_HARNESS_LOG_LEVEL names, so its stdout never changes."""

from __future__ import annotations

# Standard library imports
import os
import subprocess
import sys
from typing import Dict, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from tests.harness.check_ticket.helpers import repo_root


class TestHarnessCommand:
    SCRIPT = ".claude/skills/ticket/scripts/spec_ids.py"
    VARIABLE = "HS_HARNESS_LOG_LEVEL"

    def run(self, level: Optional[str]) -> subprocess.CompletedProcess[str]:
        env: Dict[str, str] = {key: value for key, value in os.environ.items() if key != self.VARIABLE}
        if level is not None:
            env[self.VARIABLE] = level
        return subprocess.run(
            [sys.executable, str(repo_root() / self.SCRIPT), "D34", "nope"],
            capture_output=True,
            text=True,
            check=False,
            env=env,
        )

    def test_the_default_level_writes_no_log(self) -> None:
        result = self.run(None)
        assert result.returncode == 1
        assert result.stdout == (
            "D34: docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md\nnope: unknown\n"
        )
        assert result.stderr == ""

    @pytest.mark.parametrize("level", ["DEBUG", "debug", "INFO"])
    def test_a_lower_level_logs_to_stderr_and_leaves_stdout_alone(self, level: str) -> None:
        result = self.run(level)
        assert result.stdout == self.run(None).stdout
        assert result.returncode == 1
        assert "INFO bootstrap_harness.specs.commands.spec_ids_command: Resolved 2 IDs, 1 unknown." in result.stderr

    def test_an_unknown_level_falls_back_to_warning_and_says_so(self) -> None:
        result = self.run("LOUD")
        assert result.stdout == self.run(None).stdout
        assert result.stderr.splitlines() == [
            "WARNING bootstrap_harness.specs.commands.spec_ids_command: "
            "Unknown log level 'LOUD' in HS_HARNESS_LOG_LEVEL. "
            "Logging at WARNING instead."
        ]

    def test_every_command_has_main_from_the_base_class(self) -> None:
        assert repo_root().resolve() == HarnessCommand.REPOSITORY
        assert getattr(HarnessCommand.handle, "__isabstractmethod__", False)
