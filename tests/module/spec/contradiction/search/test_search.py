from __future__ import annotations

import json
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.module.spec.exception import SESpecFolderMissing
from tests.module.spec.contradiction.search.helpers import ContradictionProject


class TestContradictionSearch:
    def test_with_no_terminal_the_question_is_a_warning_and_the_code_is_success(self, tmp_path: Path) -> None:
        code, output = ContradictionProject(tmp_path).run_search()

        assert code == ExitCode.SUCCESS
        assert "WARN  contradiction" in output
        assert "Possible" in output
        assert "Nothing was changed." in output

    def test_json_is_one_object_with_one_contradiction_question(self, tmp_path: Path) -> None:
        code, output = ContradictionProject(tmp_path).run_search(SpecReportFormat.JSON)

        data = json.loads(output)
        assert code == ExitCode.SUCCESS
        assert list(data) == ["questions"]
        assert len(data["questions"]) == 1
        assert data["questions"][0]["check"] == "contradiction"

    def test_a_corpus_with_no_contradiction_prints_no_question(self, tmp_path: Path) -> None:
        code, output = ContradictionProject(tmp_path, contradictions=False).run_search()

        assert code == ExitCode.SUCCESS
        assert "WARN" not in output

    def test_a_missing_folder_is_refused(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)

        with pytest.raises(SESpecFolderMissing):
            project.run_search(folder="docs/missing")

    def test_no_page_changes(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        before = project.snapshot()

        project.run_search()
        project.run_search(SpecReportFormat.JSON)

        assert project.snapshot() == before
