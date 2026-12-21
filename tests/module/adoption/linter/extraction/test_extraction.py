from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.linter.file.enums import UnreadFileReason
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.module.adoption.linter.extraction.extraction import LinterExtraction
from tests.module.adoption.linter.extraction.stand_in_pack import StandInPack


def a_finding(files: List[str]) -> LanguageFinding:
    return LanguageFinding(id="newtool", name="Newtool", folders=["."], config_files=files)


def write(root: Path, name: str, text: str) -> None:
    (root / name).write_text(text, encoding="utf-8")


class TestLinterExtraction:
    def test_the_rules_are_numbered_from_the_first_number(self, tmp_path: Path) -> None:
        write(tmp_path, "newtool.toml", "indent = 4\nwidth = 80\n")
        outcome = LinterExtraction(tmp_path).extract([(a_finding(["newtool.toml"]), StandInPack())], first_number=5)
        assert [rule.id for rule in outcome.rules] == ["AR-05", "AR-06"]
        assert outcome.unread == []

    def test_the_numbers_start_at_one_by_default(self, tmp_path: Path) -> None:
        write(tmp_path, "newtool.toml", "indent = 4\n")
        outcome = LinterExtraction(tmp_path).extract([(a_finding(["newtool.toml"]), StandInPack())])
        assert [rule.id for rule in outcome.rules] == ["AR-01"]

    def test_a_pack_added_without_changing_the_engine_gives_rules_with_their_file_and_line(
        self, tmp_path: Path
    ) -> None:
        write(tmp_path, "newtool.toml", "indent = 4\nwidth = 80\n")
        outcome = LinterExtraction(tmp_path).extract([(a_finding(["newtool.toml"]), StandInPack())])
        second = outcome.rules[1]
        assert second.statement == "width = 80"
        assert second.language == "newtool"
        assert second.sources[0].path == "newtool.toml"
        assert second.sources[0].line_start == 2
        assert second.sources[0].read_by == "newtool"

    def test_a_file_with_no_reader_is_listed_and_gives_no_rule(self, tmp_path: Path) -> None:
        write(tmp_path, "legacy.toml", "indent = 4\n")
        pack = StandInPack(unsupported=["legacy.toml"])
        outcome = LinterExtraction(tmp_path).extract([(a_finding(["legacy.toml"]), pack)])
        assert outcome.rules == []
        assert len(outcome.unread) == 1
        unread = outcome.unread[0]
        assert unread.path == "legacy.toml"
        assert unread.read_by == "newtool"
        assert unread.reason == UnreadFileReason.NO_READER

    def test_an_unparsable_file_is_listed_with_its_file_and_line_while_the_others_are_read(
        self, tmp_path: Path
    ) -> None:
        write(tmp_path, "broken.toml", "indent = 4\n= oops\n")
        write(tmp_path, "newtool.toml", "width = 80\n")
        pack = StandInPack(unreadable=[("broken.toml", "expected a key")])
        outcome = LinterExtraction(tmp_path).extract([(a_finding(["broken.toml", "newtool.toml"]), pack)])
        assert [rule.statement for rule in outcome.rules] == ["width = 80"]
        assert len(outcome.unread) == 1
        assert outcome.unread[0].reason == UnreadFileReason.UNPARSABLE
        assert "broken.toml line 2" in outcome.unread[0].message

    def test_the_same_setting_in_two_files_is_one_rule_with_both_sources(self, tmp_path: Path) -> None:
        write(tmp_path, "a.toml", "width = 80\n")
        write(tmp_path, "b.toml", "indent = 4\nwidth = 80\n")
        outcome = LinterExtraction(tmp_path).extract([(a_finding(["a.toml", "b.toml"]), StandInPack())])
        assert [rule.statement for rule in outcome.rules] == ["width = 80", "indent = 4"]
        assert [source.path for source in outcome.rules[0].sources] == ["a.toml", "b.toml"]
        assert [rule.id for rule in outcome.rules] == ["AR-01", "AR-02"]

    @pytest.mark.parametrize(
        "pack",
        [StandInPack(unsupported=["x.toml"]), StandInPack(unreadable=[("x.toml", "bad")])],
        ids=["no-reader", "unparsable"],
    )
    def test_an_unread_file_is_logged_at_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, pack: StandInPack
    ) -> None:
        write(tmp_path, "x.toml", "indent = 4\n")
        with caplog.at_level("DEBUG"):
            LinterExtraction(tmp_path).extract([(a_finding(["x.toml"]), pack)])
        assert [record for record in caplog.records if record.levelname == "WARNING"]

    def test_no_log_line_holds_a_statement(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        write(tmp_path, "newtool.toml", "secretive-statement = 42\n")
        with caplog.at_level("DEBUG"):
            LinterExtraction(tmp_path).extract([(a_finding(["newtool.toml"]), StandInPack())])
        assert "secretive-statement" not in caplog.text
