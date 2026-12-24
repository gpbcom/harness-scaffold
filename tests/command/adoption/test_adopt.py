from __future__ import annotations

import re
from pathlib import Path
from typing import List

import pytest

from hscaffold.command.adoption.adopt import AdoptCommand
from tests.command.adoption.sample_project import SampleProject


class TestAdoptCommand:
    ROWS = ("Languages", "Git host", "CI", "Hooks", "Code owners", "AI tool files", "Specifications")
    PYTHON_EXPECTED = [
        "Python (uv)",
        "GitHub (origin: github.com/acme/acme-api)",
        ".github/workflows/ci.yml",
        "CLAUDE.md",
    ]
    TYPESCRIPT_EXPECTED = [
        "TypeScript (pnpm)",
        "GitHub (origin: github.com/acme/acme-web)",
        ".github/workflows/ci.yml",
        "AGENTS.md",
    ]

    @pytest.fixture
    def sample(self) -> SampleProject:
        return SampleProject()

    def _build(self, sample: SampleProject, kind: str, folder: Path) -> Path:
        return sample.python(folder) if kind == "python" else sample.typescript(folder)

    @pytest.mark.parametrize(("kind", "expected"), [("python", PYTHON_EXPECTED), ("typescript", TYPESCRIPT_EXPECTED)])
    def test_the_scan_prints_what_it_found_in_each_sample(
        self, kind: str, expected: List[str], sample: SampleProject, tmp_path: Path
    ) -> None:
        project = self._build(sample, kind, tmp_path / "project")
        code, out, _ = sample.run(["adopt", "--scan-only"], project, tmp_path / "home")
        assert code == 0
        assert re.search(r"Scanned .+ in [0-9.]+ s\. Nothing was written\.", out)
        for row in self.ROWS:
            assert row in out
        for text in expected:
            assert text in out

    @pytest.mark.parametrize("kind", ["python", "typescript"])
    def test_the_scan_leaves_the_hash_of_the_folder_unchanged(
        self, kind: str, sample: SampleProject, tmp_path: Path
    ) -> None:
        project = self._build(sample, kind, tmp_path / "project")
        before, names = sample.digest(project), sample.names(project)
        code, _, _ = sample.run(["adopt", "--scan-only"], project, tmp_path / "home")
        assert code == 0
        assert sample.names(project) == names
        assert sample.digest(project) == before

    def test_a_second_scan_gives_the_same_output(self, sample: SampleProject, tmp_path: Path) -> None:
        project = sample.python(tmp_path / "project")
        first = sample.run(["adopt", "--scan-only"], project, tmp_path / "home")
        second = sample.run(["adopt", "--scan-only"], project, tmp_path / "home")
        assert first[0] == 0
        assert re.sub(r" in [0-9.]+ s", "", second[1]) == re.sub(r" in [0-9.]+ s", "", first[1])

    def test_a_repository_with_no_remote_prints_plain_git(self, sample: SampleProject, tmp_path: Path) -> None:
        project = sample.python(tmp_path / "project", remote=None)
        code, out, _ = sample.run(["adopt", "--scan-only"], project, tmp_path / "home")
        assert code == 0
        assert "plain Git" in out
        assert "GitHub" not in out

    def test_an_ai_tool_file_without_its_executable_says_why_inference_did_not_run(
        self, sample: SampleProject, tmp_path: Path
    ) -> None:
        project = sample.python(tmp_path / "project", remote=None)
        code, out, _ = sample.run(["adopt"], project, tmp_path / "home")
        assert code == 1
        assert re.search(r"\] skipped .*(Claude Code|claude-code)", " ".join(out.split()))
        assert "Nothing written: no terminal to confirm." in " ".join(out.split())

    def test_an_installed_pack_is_listed(self, sample: SampleProject, tmp_path: Path) -> None:
        project = sample.python(tmp_path / "project")
        site = tmp_path / "site"
        site.mkdir()
        sample.pack(site, "cobol", "Cobol", "copybook")
        code, out, _ = sample.run(["adopt", "--scan-only"], project, tmp_path / "home", site=site)
        assert code == 0
        assert "Cobol (copybook)" in out

    def test_the_help_shows_the_from_option_and_its_text(self, sample: SampleProject, tmp_path: Path) -> None:
        code, out, _ = sample.run(["adopt", "--help"], tmp_path, tmp_path / "home")
        assert code == 0
        assert "--from" in out
        assert AdoptCommand.IMPORT_FROM_HELP in " ".join(out.split())

    @pytest.mark.parametrize("source", ["bmad", "openspec"])
    def test_from_takes_bmad_and_openspec(self, source: str, sample: SampleProject, tmp_path: Path) -> None:
        folder = tmp_path / "empty"
        folder.mkdir()
        _, out, err = sample.run(["adopt", "--from", source], folder, tmp_path / "home")
        assert "No such option" not in out + err
        assert "Invalid value" not in out + err

    def test_from_with_another_value_is_a_usage_error(self, sample: SampleProject, tmp_path: Path) -> None:
        code, out, err = sample.run(["adopt", "--from", "other"], tmp_path, tmp_path / "home")
        assert code == 2
        assert "Invalid value" in out + err
