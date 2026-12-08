from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.modules.setup.interviews.exceptions import SEInterviewMarkersUnreadable
from hscaffold.modules.setup.interviews.proposals.interview_proposal_scan import ProposalScan


def _snapshot(folder: Path) -> Dict[str, str]:
    return {
        str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def _names(folder: Path) -> List[str]:
    return sorted(str(path.relative_to(folder)) for path in folder.rglob("*"))


def _markers_file(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "markers.yaml"
    path.write_text(text, encoding="utf-8")
    return path


class TestProposalScan:
    def test_a_pyproject_gives_the_python_language_finding(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()
        (project / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
        findings = ProposalScan(project).findings()
        assert [(f.harness_key, f.value, f.source) for f in findings] == [("languages", "python", "pyproject.toml")]

    def test_a_folder_with_no_recognised_file_gives_no_finding(self, tmp_path: Path) -> None:
        (tmp_path / "notes.txt").write_text("hello", encoding="utf-8")
        assert ProposalScan(tmp_path).findings() == []

    def test_an_empty_folder_holds_no_project(self, tmp_path: Path) -> None:
        assert ProposalScan(tmp_path).holds_project() is False

    def test_a_folder_with_only_git_and_harness_yaml_holds_no_project(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        (tmp_path / "harness.yaml").write_text("x: 1\n", encoding="utf-8")
        assert ProposalScan(tmp_path).holds_project() is False

    def test_a_folder_with_any_other_file_holds_a_project(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("x: 1\n", encoding="utf-8")
        (tmp_path / "README.md").write_text("hi", encoding="utf-8")
        assert ProposalScan(tmp_path).holds_project() is True

    def test_two_markers_of_one_key_with_different_values_both_give_a_finding(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()
        (project / "pyproject.toml").write_text("", encoding="utf-8")
        (project / "setup.py").write_text("", encoding="utf-8")
        markers = _markers_file(
            tmp_path,
            "markers:\n"
            "  - {file: setup.py, harness-key: languages, value: python-legacy}\n"
            "  - {file: pyproject.toml, harness-key: languages, value: python}\n",
        )
        findings = ProposalScan(project, markers).findings()
        assert [(f.harness_key, f.value, f.source) for f in findings] == [
            ("languages", "python", "pyproject.toml"),
            ("languages", "python-legacy", "setup.py"),
        ]

    def test_a_marker_whose_file_is_a_folder_gives_no_finding(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        (project / "pyproject.toml").mkdir(parents=True)
        assert ProposalScan(project).findings() == []

    def test_the_scan_changes_no_file(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        (project / "src").mkdir(parents=True)
        (project / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
        (project / "src" / "a.py").write_text("print(1)\n", encoding="utf-8")
        before_hashes, before_names = _snapshot(project), _names(project)
        scan = ProposalScan(project)
        scan.holds_project()
        scan.findings()
        assert _snapshot(project) == before_hashes
        assert _names(project) == before_names

    @pytest.mark.parametrize(
        "text",
        [
            "markers: [unclosed\n  - : :\n",
            "just a string\n",
            "other: []\n",
            "markers: not-a-list\n",
            "markers:\n  - {file: a.txt, harness-key: languages}\n",
            "markers:\n  - {file: a.txt, harness-key: languages, value: x, extra: 1}\n",
            "markers:\n  - just-a-string\n",
        ],
    )
    def test_a_markers_file_that_is_not_valid_raises(self, tmp_path: Path, text: str) -> None:
        scan = ProposalScan(tmp_path, _markers_file(tmp_path, text))
        with pytest.raises(SEInterviewMarkersUnreadable):
            scan.markers()

    def test_a_missing_markers_file_raises(self, tmp_path: Path) -> None:
        scan = ProposalScan(tmp_path, tmp_path / "absent.yaml")
        with pytest.raises(SEInterviewMarkersUnreadable):
            scan.markers()

    def test_a_markers_path_that_is_a_folder_raises(self, tmp_path: Path) -> None:
        scan = ProposalScan(tmp_path, tmp_path)
        with pytest.raises(SEInterviewMarkersUnreadable):
            scan.markers()

    def test_findings_of_an_unreadable_markers_file_raise(self, tmp_path: Path) -> None:
        scan = ProposalScan(tmp_path, tmp_path / "absent.yaml")
        with pytest.raises(SEInterviewMarkersUnreadable):
            scan.findings()

    def test_the_shipped_markers_file_loads(self, tmp_path: Path) -> None:
        markers = ProposalScan(tmp_path).markers()
        assert [(m.file, m.harness_key, m.value) for m in markers] == [("pyproject.toml", "languages", "python")]
