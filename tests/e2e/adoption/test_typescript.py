from __future__ import annotations

from pathlib import Path

import pytest

from tests.e2e.adoption.sample import AdoptionSample


class TestTypeScriptAdoption:
    @pytest.fixture
    def sample(self, tmp_path: Path) -> AdoptionSample:
        return AdoptionSample(tmp_path).typescript()

    def test_every_replaced_file_has_a_backup_with_the_same_bytes(self, sample: AdoptionSample) -> None:
        before = sample.files()
        code, output = sample.run("adopt", "--yes")
        assert code == 0, output
        after = sample.files()
        replaced = [name for name, content in before.items() if after.get(name) != content]
        assert "CLAUDE.md" in replaced
        runs = sample.backup_runs()
        assert len(runs) == 1
        for name in replaced:
            assert after[f"{AdoptionSample.BACKUPS}/{runs[0]}/{name}"] == before[name]
        assert sample.backed_up() == sorted(replaced)

    def test_the_configuration_the_manifest_and_the_report_are_written(self, sample: AdoptionSample) -> None:
        code, output = sample.run("adopt", "--yes")
        assert code == 0, output
        for name in ("harness.yaml", sample.MANIFEST, sample.REPORT_MARKDOWN, sample.REPORT_JSON):
            assert (sample.root / name).is_file(), name
        for name in ("harness.yaml", "CLAUDE.md"):
            assert b"\r" not in (sample.root / name).read_bytes(), name

    def test_every_path_of_the_report_uses_forward_slashes(self, sample: AdoptionSample) -> None:
        code, output = sample.run("adopt", "--yes")
        assert code == 0, output
        installed = sample.installed()
        assert "CLAUDE.md" in installed
        for name in installed:
            assert (sample.root / name).is_file(), name
        assert not [text for text in sample.strings(sample.report()) if "\\" in text]
        assert "\\" not in (sample.root / sample.REPORT_MARKDOWN).read_text(encoding="utf-8")

    def test_the_doctor_passes_on_the_adopted_project(self, sample: AdoptionSample) -> None:
        code, output = sample.run("adopt", "--yes")
        assert code == 0, output
        code, output = sample.run("doctor")
        assert code == 0, output
