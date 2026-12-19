from __future__ import annotations

import os
from pathlib import Path

import pytest

from tests.command.adoption.sample_project import SampleProject


class TestAdoptFailure:
    @pytest.fixture
    def sample(self) -> SampleProject:
        return SampleProject()

    def test_an_empty_folder_exits_non_zero_writes_nothing_and_names_init(
        self, sample: SampleProject, tmp_path: Path
    ) -> None:
        empty = tmp_path / "empty"
        empty.mkdir()
        code, _, err = sample.run(["adopt"], empty, tmp_path / "home")
        assert code != 0
        assert sample.names(empty) == []
        assert "Nothing found in" in err
        assert 'Run "hscaffold init" to set up a new project.' in err

    def test_an_unreadable_file_is_listed_with_its_reason(self, sample: SampleProject, tmp_path: Path) -> None:
        project = sample.python(tmp_path / "project")
        unreadable = project / "CLAUDE.md"
        unreadable.chmod(0o000)
        try:
            if os.access(unreadable, os.R_OK):
                pytest.skip("The file stays readable for this user or system.")
            code, out, _ = sample.run(["adopt", "--scan-only"], project, tmp_path / "home")
        finally:
            unreadable.chmod(0o644)
        assert code == 0
        assert "Not read" in out
        assert "CLAUDE.md" in out
        assert "permission denied" in out.lower()

    def test_a_token_in_a_file_and_in_the_remote_is_in_no_output_and_no_log(
        self, sample: SampleProject, tmp_path: Path
    ) -> None:
        file_token = "ghp_" + "0123456789abcdef0123456789abcdef0123"
        remote_token = "glpat-" + "9876543210fedcba9876"
        project = sample.python(
            tmp_path / "project",
            remote=f"https://deploy:{remote_token}@github.com/acme/acme-api.git",
            claude_text=f"# Rules\n\nDeploy with token {file_token}\n",
            ci_text=f"name: ci\non: push\nenv:\n  TOKEN: {file_token}\njobs: {{}}\n",
        )
        home = tmp_path / "home"
        code, out, err = sample.run(["adopt", "--scan-only"], project, home, level="DEBUG")
        log = sample.log_text(home)
        assert code == 0
        assert "CLAUDE.md" in out
        for token in (file_token, remote_token):
            assert token not in out
            assert token not in err
            assert token not in log

    def test_a_pack_that_raises_is_named_marked_not_scanned_and_the_exit_code_is_zero(
        self, sample: SampleProject, tmp_path: Path
    ) -> None:
        project = sample.python(tmp_path / "project")
        site = tmp_path / "site"
        site.mkdir()
        sample.pack(site, "broken-pack", "Broken", None, failing=True)
        code, out, err = sample.run(["adopt", "--scan-only"], project, tmp_path / "home", site=site)
        assert code == 0
        assert "broken-pack" in out + err
        assert "not scanned" in out
