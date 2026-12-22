from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from tests.harness.check_plan.helpers import APPROVED, TICKET_ID, run_script, with_change, write_plan

T8_05_PATH = "src/hscaffold/model/module/qa/../../../module/qa/verdict/quarantine/quarantine.py"
T8_05_NORMAL = "src/hscaffold/module/qa/verdict/quarantine/quarantine.py"


class TestCheckPlanNormalPaths:
    @pytest.mark.parametrize(
        ("path", "normal"),
        [
            pytest.param(T8_05_PATH, T8_05_NORMAL, id="t8-05-dot-dot"),
            pytest.param("src/hscaffold/./module/run.py", "src/hscaffold/module/run.py", id="dot-segment"),
            pytest.param("./src/hscaffold/module/run.py", "src/hscaffold/module/run.py", id="leading-dot-slash"),
            pytest.param("src//hscaffold/module/run.py", "src/hscaffold/module/run.py", id="double-slash"),
            pytest.param("src\\hscaffold\\module\\run.py", "src/hscaffold/module/run.py", id="backslash"),
            pytest.param("/src/hscaffold/module/run.py", None, id="leading-slash"),
            pytest.param("../harness-scaffold/src/run.py", None, id="out-of-the-repository"),
        ],
    )
    def test_a_files_entry_not_in_normal_form_is_refused_with_its_normal_form(
        self, tmp_path: Path, path: str, normal: Optional[str]
    ) -> None:
        write_plan(tmp_path, APPROVED, with_change(3, "files", ["src/k04.py", path]))
        result = run_script(TICKET_ID, "--root", str(tmp_path))
        assert result.returncode == 1
        lines = [line for line in result.stdout.splitlines() if "normalised path" in line]
        assert len(lines) == 1
        assert "task K04" in lines[0]
        assert repr(path) in lines[0]
        if normal is None:
            assert "write it from the repository root" in lines[0]
        else:
            assert f"write {normal!r}" in lines[0]

    @pytest.mark.parametrize(
        "path",
        [
            pytest.param(T8_05_NORMAL, id="file"),
            pytest.param("src/hscaffold/module/qa/.graphify/", id="folder-with-trailing-slash"),
            pytest.param("tests/module/qa/verdict/*.py", id="glob"),
            pytest.param("docs/tickets/T8.05/tests-evidences/run.log", id="dotted-folder-names"),
        ],
    )
    def test_a_normalised_files_entry_passes(self, tmp_path: Path, path: str) -> None:
        write_plan(tmp_path, APPROVED, with_change(3, "files", ["src/k04.py", path]))
        result = run_script(TICKET_ID, "--root", str(tmp_path))
        assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
