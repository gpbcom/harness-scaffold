from __future__ import annotations

from pathlib import Path

import pytest

from tests.e2e.adoption.sample import AdoptionSample


class TestAdoptionRerun:
    @pytest.fixture(params=["python", "typescript"])
    def sample(self, tmp_path: Path, request: pytest.FixtureRequest) -> AdoptionSample:
        sample = AdoptionSample(tmp_path)
        return sample.python() if request.param == "python" else sample.typescript()

    def test_a_second_run_changes_no_file_and_makes_no_backup(self, sample: AdoptionSample) -> None:
        code, output = sample.run("adopt", "--yes")
        assert code == 0, output
        before, runs = sample.hashes(), sample.backup_runs()
        code, output = sample.run("adopt", "--yes")
        assert code == 0, output
        assert "Nothing to change. The project is already adopted." in output
        assert sample.hashes() == before
        assert sample.backup_runs() == runs
        assert len(runs) == 1

    def test_without_yes_and_without_a_terminal_the_preview_writes_nothing(self, sample: AdoptionSample) -> None:
        before = sample.hashes()
        code, output = sample.run("adopt")
        assert code == 1, output
        assert "Changes to" in output
        assert "CLAUDE.md" in output
        assert sample.hashes() == before
        assert not (sample.root / ".hscaffold").exists()
