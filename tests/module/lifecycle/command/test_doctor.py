from __future__ import annotations

import re
from pathlib import Path
from typing import Tuple

from hscaffold.command.lifecycle.doctor import DoctorCommand
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from tests.module.lifecycle.command.helpers import MANAGED_PATHS, install, run_script, snapshot

FIX = "Move the change to .hscaffold/overrides/, then run hscaffold upgrade."


class TestDoctorCommand:
    def edited(self, project: Path) -> None:
        install(project, AiToolScope.PROJECT, {path: b"managed\n" for path in MANAGED_PATHS})
        (project / MANAGED_PATHS[0]).write_bytes(b"edited by hand\n")

    def steady(self, result: Tuple[int, str, str]) -> Tuple[int, str, str]:
        """Leave out of the log lines what changes at every run: the time, the process and the thread."""
        code, stdout, stderr = result
        stderr = re.sub(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3} - ", "", stderr, flags=re.MULTILINE)
        return code, stdout, re.sub(r" - (\w+):\d+ - (\w+):\d+ - ", r" - \1 - \2 - ", stderr)

    def test_the_command_is_named_doctor(self) -> None:
        assert DoctorCommand.NAME == "doctor"

    def test_a_hand_edited_file_is_named_with_its_fix_and_the_exit_code_is_1(self, project: Path, home: Path) -> None:
        self.edited(project)
        code, stdout, stderr = run_script(["doctor"], project, home)
        assert code == 1
        assert MANAGED_PATHS[0] in stdout + stderr
        assert FIX in " ".join((stdout + stderr).split())

    def test_a_second_doctor_gives_the_same_output_and_changes_nothing(self, project: Path, home: Path) -> None:
        self.edited(project)
        first = run_script(["doctor"], project, home)
        before = snapshot(project)
        second = run_script(["doctor"], project, home)
        assert self.steady(second) == self.steady(first)
        assert snapshot(project) == before

    def test_upgrade_without_a_harness_yaml_exits_2(self, project: Path, home: Path) -> None:
        (project / "harness.yaml").unlink()
        code, _, _ = run_script(["upgrade", "--yes"], project, home)
        assert code == 2
