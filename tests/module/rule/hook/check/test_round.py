from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.module.rule.hook.check.check import CheckTouchedHook


class TestRound:
    def test_the_count_is_zero_at_first(self, tmp_path: Path) -> None:
        assert CheckTouchedHook().round_count(tmp_path) == 0

    def test_the_count_stays_zero_for_an_unreadable_file(self, tmp_path: Path) -> None:
        (tmp_path / CheckTouchedHook.ROUND_FILE_NAME).mkdir()

        assert CheckTouchedHook().round_count(tmp_path) == 0

    def test_advance_counts_one_then_two(self, tmp_path: Path) -> None:
        hook = CheckTouchedHook()

        assert hook.advance_round(tmp_path) == 1
        assert hook.advance_round(tmp_path) == 2
        assert hook.round_count(tmp_path) == 2
        assert (tmp_path / CheckTouchedHook.ROUND_FILE_NAME).read_text(encoding="utf-8").strip() == "2"

    def test_a_new_instance_reads_the_same_count(self, tmp_path: Path) -> None:
        CheckTouchedHook().advance_round(tmp_path)

        assert CheckTouchedHook().round_count(tmp_path) == 1

    def test_reset_brings_the_count_back_to_zero(self, tmp_path: Path) -> None:
        hook = CheckTouchedHook()
        hook.advance_round(tmp_path)

        hook.reset_rounds(tmp_path)

        assert hook.round_count(tmp_path) == 0
        assert not (tmp_path / CheckTouchedHook.ROUND_FILE_NAME).exists()

    def test_reset_without_a_file_does_nothing(self, tmp_path: Path) -> None:
        CheckTouchedHook().reset_rounds(tmp_path)

        assert CheckTouchedHook().round_count(tmp_path) == 0
