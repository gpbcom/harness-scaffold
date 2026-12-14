from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.module.rule.hook.check.round import FixRound


class TestFixRound:
    def test_the_count_is_zero_at_first(self, tmp_path: Path) -> None:
        assert FixRound(tmp_path).count() == 0

    def test_the_count_stays_zero_for_an_unreadable_file(self, tmp_path: Path) -> None:
        (tmp_path / FixRound.FILE_NAME).mkdir()

        assert FixRound(tmp_path).count() == 0

    def test_advance_counts_one_then_two(self, tmp_path: Path) -> None:
        rounds = FixRound(tmp_path)

        assert rounds.advance() == 1
        assert rounds.advance() == 2
        assert rounds.count() == 2
        assert (tmp_path / FixRound.FILE_NAME).read_text(encoding="utf-8").strip() == "2"

    def test_a_new_instance_reads_the_same_count(self, tmp_path: Path) -> None:
        FixRound(tmp_path).advance()

        assert FixRound(tmp_path).count() == 1

    def test_reset_brings_the_count_back_to_zero(self, tmp_path: Path) -> None:
        rounds = FixRound(tmp_path)
        rounds.advance()

        rounds.reset()

        assert rounds.count() == 0
        assert not (tmp_path / FixRound.FILE_NAME).exists()

    def test_reset_without_a_file_does_nothing(self, tmp_path: Path) -> None:
        FixRound(tmp_path).reset()

        assert FixRound(tmp_path).count() == 0
