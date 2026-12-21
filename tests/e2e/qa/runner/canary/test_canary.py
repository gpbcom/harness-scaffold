from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.qa.runner.canary.canary import Canary


class TestCanary:
    @pytest.fixture
    def canary(self) -> Canary:
        return Canary()

    @pytest.fixture
    def code(self, tmp_path: Path) -> Path:
        folder = tmp_path / "code"
        folder.mkdir()
        return folder

    def test_plant_writes_the_token_in_the_canary_file(self, canary: Canary, code: Path) -> None:
        token = canary.plant(code)
        assert token.startswith("hscaffold-canary-")
        assert (code / ".hscaffold-canary").read_text(encoding="utf-8") == token
        assert canary.token == token

    def test_the_token_is_unset_before_the_plant(self, canary: Canary) -> None:
        assert canary.token is None

    def test_two_plants_give_different_tokens(self, code: Path) -> None:
        assert Canary().plant(code) != Canary().plant(code)

    def test_scan_finds_a_copy_in_a_nested_output_file(self, canary: Canary, code: Path, tmp_path: Path) -> None:
        token = canary.plant(code)
        outputs = tmp_path / "outputs"
        (outputs / "run" / "logs").mkdir(parents=True)
        leak = outputs / "run" / "logs" / "report.txt"
        leak.write_text(f"before {token} after", encoding="utf-8")
        (outputs / "run" / "clean.txt").write_text("nothing here", encoding="utf-8")
        assert canary.scan([outputs]) == [leak]

    def test_scan_finds_nothing_in_clean_outputs(self, canary: Canary, code: Path, tmp_path: Path) -> None:
        canary.plant(code)
        outputs = tmp_path / "outputs"
        outputs.mkdir()
        (outputs / "report.txt").write_text("all good", encoding="utf-8")
        assert canary.scan([outputs]) == []

    def test_scan_finds_nothing_in_a_missing_folder(self, canary: Canary, code: Path, tmp_path: Path) -> None:
        canary.plant(code)
        assert canary.scan([tmp_path / "missing"]) == []

    def test_scan_finds_nothing_before_the_plant(self, canary: Canary, tmp_path: Path) -> None:
        outputs = tmp_path / "outputs"
        outputs.mkdir()
        (outputs / "report.txt").write_text("hscaffold-canary-abc", encoding="utf-8")
        assert canary.scan([outputs]) == []

    def test_remove_deletes_the_file(self, canary: Canary, code: Path) -> None:
        canary.plant(code)
        canary.remove(code)
        assert not (code / ".hscaffold-canary").exists()

    def test_remove_does_nothing_when_the_file_is_missing(self, canary: Canary, code: Path) -> None:
        canary.remove(code)
        assert not (code / ".hscaffold-canary").exists()
