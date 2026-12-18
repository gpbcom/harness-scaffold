from __future__ import annotations

import asyncio
import re
from pathlib import Path
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.exception import SESpecBaseUnreadable
from hscaffold.module.spec.gate.gate import SpecGate
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestSpecGate:
    ROUTE = '@router.get("/items")'
    COVERAGE = "docs/harness/retro-specs/coverage/unowned.md"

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

    def _source(self, decorator: str = ROUTE, comment: str = "") -> str:
        lines = ["from fastapi import APIRouter", "", "router = APIRouter()", ""]
        if comment:
            lines.append(comment)
        lines += [decorator, "def list_items():", "    return []", ""]
        return "\n".join(lines)

    def _line_of(self, source: str, text: str) -> int:
        return next(number for number, line in enumerate(source.splitlines(), start=1) if line.startswith(text))

    def _gate(
        self,
        project: CheckProject,
        reference: Optional[str] = "develop",
        files: Optional[List[str]] = None,
    ) -> Tuple[ExitCode, str]:
        probe = TtyProbe(interactive=False)
        gate = SpecGate(project.roots(), console=TerminalConsole(probe=probe))
        code = asyncio.run(gate.gate(reference=reference, files=files))
        return code, probe.output.getvalue()

    def test_an_added_route_with_no_id_and_no_row_fails_with_its_kind_name_file_and_line(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        source = self._source()
        self._write(project, "src/api.py", source)

        code, output = self._gate(project)

        line = self._line_of(source, "@router")
        assert code == ExitCode.FAILURE
        assert re.search(rf"^FAIL  src/api\.py  line {line}  route GET /items: .+$", output, re.MULTILINE)
        assert len(output.splitlines()) == 1

    def test_an_added_route_citing_an_existing_id_passes_and_prints_nothing(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/api.py", self._source(comment="# Specified by UC-F4-01."))

        assert self._gate(project) == (ExitCode.SUCCESS, "")

    def test_an_added_route_citing_an_id_on_its_own_line_passes(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/api.py", self._source(decorator='@router.get("/items")  # BR-F4-01'))

        assert self._gate(project) == (ExitCode.SUCCESS, "")

    def test_an_added_route_with_a_valid_row_in_its_owners_coverage_file_passes(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        source = self._source()
        line = self._line_of(source, "@router")
        self._write(project, "src/api.py", source)
        self._write(
            project,
            self.COVERAGE,
            "# Coverage of unowned\n\n**Scanned:** route\n\n**Not scanned:** job, event, state, screen\n\n"
            "| Kind | Item | Evidence | Covered by |\n| --- | --- | --- | --- |\n"
            f"| route | GET /items | [src/api.py#L{line}](../../../../src/api.py#L{line}) | UC-F4-01, BR-F4-02 |\n",
        )

        assert self._gate(project) == (ExitCode.SUCCESS, "")

    def test_a_cited_id_no_page_holds_fails_and_the_reason_names_it(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/api.py", self._source(comment="# See BR-F4-99."))

        code, output = self._gate(project)

        assert code == ExitCode.FAILURE
        assert re.search(r"^FAIL  src/api\.py  line \d+  route GET /items: .*BR-F4-99", output, re.MULTILINE)

    @pytest.mark.parametrize("cell", ["", "some words", "BR-F4-99", "🚫 not specified: D99"])
    def test_a_row_with_an_invalid_cell_fails_with_a_reason(self, tmp_path: Path, cell: str) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/api.py", self._source())
        self._write(
            project,
            self.COVERAGE,
            "# Coverage of unowned\n\n**Scanned:** route\n\n**Not scanned:** job, event, state, screen\n\n"
            "| Kind | Item | Evidence | Covered by |\n| --- | --- | --- | --- |\n"
            f"| route | GET /items | [src/api.py#L5](../../../../src/api.py#L5) | {cell} |\n",
        )

        code, output = self._gate(project)

        assert code == ExitCode.FAILURE
        assert re.search(r"^FAIL  src/api\.py  line \d+  route GET /items: .+$", output, re.MULTILINE)

    def test_a_legacy_route_left_alone_in_a_changed_file_passes(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._git(project, "checkout", "develop")
        self._write(project, "src/api.py", self._source())
        self._commit(project, "legacy")
        self._git(project, "checkout", "-b", "change")
        self._write(project, "src/api.py", self._source() + "\n\ndef helper():\n    return 1\n")

        assert self._gate(project) == (ExitCode.SUCCESS, "")

    def test_a_route_added_beside_a_legacy_one_is_the_only_finding(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._git(project, "checkout", "develop")
        self._write(project, "src/api.py", self._source())
        self._commit(project, "legacy")
        self._git(project, "checkout", "-b", "change")
        added = self._source() + '\n\n@router.post("/orders")\ndef create_order():\n    return {}\n'
        self._write(project, "src/api.py", added)

        code, output = self._gate(project)

        assert code == ExitCode.FAILURE
        assert [line.split("  ")[1] for line in output.splitlines()] == ["src/api.py"]
        assert "POST /orders" in output
        assert "GET /items" not in output

    def test_a_new_untracked_file_is_judged(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/untracked.py", self._source())

        code, output = self._gate(project)

        assert code == ExitCode.FAILURE
        assert "FAIL  src/untracked.py" in output

    def test_a_moved_file_is_judged_in_its_new_place(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._git(project, "checkout", "develop")
        self._write(project, "src/old.py", self._source())
        self._commit(project, "legacy")
        self._git(project, "checkout", "-b", "change")
        (project.root / "src" / "api").mkdir()
        self._git(project, "mv", "src/old.py", "src/api/new.py")

        code, output = self._gate(project)

        assert code == ExitCode.FAILURE
        assert "FAIL  src/api/new.py  line" in output
        assert "src/old.py" not in output

    def test_a_committed_change_on_a_branch_is_judged(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/api.py", self._source())
        self._commit(project, "route")

        code, output = self._gate(project)

        assert code == ExitCode.FAILURE
        assert "FAIL  src/api.py" in output

    def test_commits_added_to_the_base_after_the_branch_started_are_no_finding(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/mine.py", "VALUE = 2\n")
        self._commit(project, "mine")
        self._git(project, "checkout", "develop")
        self._write(project, "src/later.py", self._source())
        self._commit(project, "later")
        self._git(project, "checkout", "feature")

        assert self._gate(project) == (ExitCode.SUCCESS, "")

    def test_only_the_files_named_are_judged(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/first.py", self._source())
        self._write(project, "src/second.py", self._source())

        code, output = self._gate(project, files=["src/second.py"])

        assert code == ExitCode.FAILURE
        assert "FAIL  src/second.py" in output
        assert "first.py" not in output

    def test_findings_are_sorted_by_file_then_line(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        two_routes = self._source() + '\n\n@router.get("/more")\ndef more():\n    return []\n'
        self._write(project, "src/b.py", two_routes)
        self._write(project, "src/a.py", self._source())

        _, output = self._gate(project)

        found = [(line.split("  ")[1], int(line.split("line ")[1].split("  ")[0])) for line in output.splitlines()]
        assert len(found) == 3
        assert found == sorted(found)

    def test_an_unreadable_base_stops_the_gate_with_exit_code_2_naming_it(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "src/api.py", self._source())

        with pytest.raises(SESpecBaseUnreadable) as caught:
            self._gate(project, reference="no-such-branch")

        assert "no-such-branch" in str(caught.value)
        assert caught.value.EXIT_CODE == ExitCode.USAGE

    def test_the_default_base_is_the_local_development_branch_on_plain_git(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        config = (project.root / "harness.yaml").read_text(encoding="utf-8")
        (project.root / "harness.yaml").write_text(config.replace("host: github", "host: plain"), encoding="utf-8")
        self._write(project, "src/api.py", self._source())

        code, output = self._gate(project, reference=None)

        assert code == ExitCode.FAILURE
        assert "FAIL  src/api.py" in output
