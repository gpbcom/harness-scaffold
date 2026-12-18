from __future__ import annotations

import asyncio
import re
from pathlib import Path
from typing import Tuple

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.gate.gate import SpecGate
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestSpecGateSkip:
    ROUTE_SOURCE = (
        "from fastapi import APIRouter\n\nrouter = APIRouter()\n\n\n"
        '@router.get("/items")\ndef list_items():\n    return []\n'
    )

    def _git(self, project: CheckProject, *arguments: str) -> str:
        return asyncio.run(GitProcess().call(list(arguments), project.root)).strip()

    def _project(self, tmp_path: Path) -> CheckProject:
        project = CheckProject(tmp_path)
        self._git(project, "init", "-b", "develop")
        self._git(project, "config", "user.name", "Tester")
        self._git(project, "config", "user.email", "tester@example.com")
        self._git(project, "config", "commit.gpgsign", "false")
        self._write(project, "src/base.py", "VALUE = 1\n")
        self._commit(project, "base")
        self._git(project, "checkout", "-b", "feature")
        return project

    def _commit(self, project: CheckProject, message: str) -> None:
        self._git(project, "add", "-A")
        self._git(project, "commit", "-m", message)

    def _write(self, project: CheckProject, relative: str, text: str) -> None:
        path = project.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _gate(self, project: CheckProject) -> Tuple[ExitCode, str]:
        probe = TtyProbe(interactive=False)
        gate = SpecGate(project.roots(), console=TerminalConsole(probe=probe))
        code = asyncio.run(gate.gate(reference="develop"))
        return code, probe.output.getvalue()

    def test_a_file_no_pack_scans_is_named_and_the_exit_code_stays_a_success(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "scripts/tool.rb", "puts 1\n")

        assert self._gate(project) == (ExitCode.SUCCESS, "SKIP  scripts/tool.rb  no scanner for this file\n")

    def test_a_file_no_pack_scans_does_not_change_a_failure_either(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "scripts/tool.rb", "puts 1\n")
        self._write(project, "src/api.py", self.ROUTE_SOURCE)

        code, output = self._gate(project)

        assert code == ExitCode.FAILURE
        assert "SKIP  scripts/tool.rb  no scanner for this file" in output
        assert "FAIL  src/api.py" in output

    def test_a_markdown_page_is_silent(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "notes/readme.md", "# Notes\n")
        self._write(project, "docs/specs/02-functional/extra.md", "# Extra\n")

        assert self._gate(project) == (ExitCode.SUCCESS, "")

    def test_test_code_is_silent_even_with_an_unspecified_route(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "tests/test_api.py", self.ROUTE_SOURCE)
        self._write(project, "src/conftest.py", self.ROUTE_SOURCE)

        assert self._gate(project) == (ExitCode.SUCCESS, "")

    def test_a_file_that_no_longer_parses_fails_with_its_name(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/base.py", "def broken(:\n")

        code, output = self._gate(project)

        assert code == ExitCode.FAILURE
        assert re.search(
            r"^FAIL  src/base\.py  line \d+  unreadable src/base\.py: the file cannot be parsed\.$",
            output,
            re.MULTILINE,
        )

    def test_a_deleted_file_is_skipped(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        (project.root / "src" / "base.py").unlink()

        assert self._gate(project) == (ExitCode.SUCCESS, "")

    def test_the_gate_switched_off_prints_nothing_and_succeeds(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        config = (project.root / "harness.yaml").read_text(encoding="utf-8")
        (project.root / "harness.yaml").write_text(config + "specs:\n  retro:\n    gate: false\n", encoding="utf-8")
        self._write(project, "src/api.py", self.ROUTE_SOURCE)
        self._write(project, "scripts/tool.rb", "puts 1\n")

        assert self._gate(project) == (ExitCode.SUCCESS, "")
