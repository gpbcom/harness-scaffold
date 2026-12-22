from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.check_plan.helpers import APPROVED, TICKET_ID, run_script, with_change, write_plan

T9_04_PATH = "tests/packaging/windows/test_workflow.py"


class TestCheckPlanFolderNames:
    @pytest.mark.parametrize(
        ("path", "folder", "why"),
        [
            pytest.param(T9_04_PATH, "tests/packaging/windows", "is not singular", id="t9-04-windows"),
            pytest.param(
                "src/hscaffold/module/git_host/host.py",
                "src/hscaffold/module/git_host",
                "holds several words",
                id="snake-case-words",
            ),
            pytest.param(
                "tests/module/release-note/test_note.py",
                "tests/module/release-note",
                "holds several words",
                id="kebab-case-words",
            ),
            pytest.param(
                "src/hscaffold/extension/adapters/git/git.py",
                "src/hscaffold/extension/adapters",
                "is not singular",
                id="plural-in-the-middle",
            ),
        ],
    )
    def test_a_files_entry_in_a_folder_the_folder_names_rule_refuses_is_refused(
        self, tmp_path: Path, path: str, folder: str, why: str
    ) -> None:
        write_plan(tmp_path, APPROVED, with_change(2, "files", ["src/k03.py", path]))
        result = run_script(TICKET_ID, "--root", str(tmp_path))
        assert result.returncode == 1
        lines = [line for line in result.stdout.splitlines() if "folder-names" in line]
        assert len(lines) == 1
        assert "task K03" in lines[0]
        assert repr(path) in lines[0]
        assert f"{folder!r}, whose name {why}" in lines[0]
        assert "one singular word" in lines[0]
        assert "nest folders for several words" in lines[0]

    @pytest.mark.parametrize(
        "path",
        [
            pytest.param("tests/packaging/winget/test_manifest.py", id="t9-04-winget"),
            pytest.param("src/hscaffold/module/status/status.py", id="uncountable"),
            pytest.param("tests/module/progress/test_progress.py", id="uncountable-in-tests"),
            pytest.param("tests/harness/check_plan/test_check_plan.py", id="harness-tests"),
            pytest.param("tests/ci/release_notes/test_notes.py", id="harness-ci-tests"),
            pytest.param("tests/convention/fixtures/folder-names/src/hscaffold/git_hosts/host.py", id="broken-fixture"),
            pytest.param("src/hscaffold/conf/templates/ai_tool/agent.py", id="templates-data"),
            pytest.param("src/hscaffold/module/qa/.graphify/graph.svg", id="not-python"),
            pytest.param("docs/tickets/T9.04/tests-evidences/run_log.py", id="outside-the-rule"),
        ],
    )
    def test_a_files_entry_the_folder_names_rule_accepts_passes(self, tmp_path: Path, path: str) -> None:
        write_plan(tmp_path, APPROVED, with_change(2, "files", ["src/k03.py", path]))
        result = run_script(TICKET_ID, "--root", str(tmp_path))
        assert (result.returncode, result.stdout, result.stderr) == (0, "", "")

    def test_a_refused_folder_is_named_once_per_task(self, tmp_path: Path) -> None:
        installer = "tests/packaging/windows/test_installer.py"
        write_plan(tmp_path, APPROVED, with_change(2, "files", ["src/k03.py", T9_04_PATH, installer]))
        result = run_script(TICKET_ID, "--root", str(tmp_path))
        assert result.returncode == 1
        lines = [line for line in result.stdout.splitlines() if "folder-names" in line]
        assert len(lines) == 1
        assert repr(T9_04_PATH) in lines[0]
