from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.modules.rules.exceptions import SERuleFileUnwritableError
from hscaffold.modules.rules.rule_text import RuleText


class TestRuleText:
    @pytest.mark.parametrize("raw", [b"one\r\ntwo\r\n", b"one\rtwo\r", b"\xef\xbb\xbfone\ntwo\n"])
    def test_crlf_cr_and_a_bom_are_read_as_lf(self, tmp_path: Path, raw: bytes) -> None:
        path = tmp_path / "a.md"
        path.write_bytes(raw)

        assert RuleText().read(path) == "one\ntwo\n"

    def test_write_returns_true_then_false_on_the_same_text(self, tmp_path: Path) -> None:
        path = tmp_path / "deep" / "a.md"
        rule_text = RuleText()

        assert rule_text.write(path, "hello\n") is True
        before = path.stat().st_mtime_ns
        assert rule_text.write(path, "hello\n") is False

        assert path.read_bytes() == b"hello\n"
        assert path.stat().st_mtime_ns == before

    def test_no_temporary_file_is_left(self, tmp_path: Path) -> None:
        path = tmp_path / "a.md"
        RuleText().write(path, "hello\n")
        RuleText().write(path, "changed\n")

        assert [item.name for item in tmp_path.iterdir()] == ["a.md"]
        assert not Path(str(path) + RuleText.TEMPORARY_SUFFIX).exists()

    def test_an_unwritable_target_is_refused_and_left_as_it_was(self, tmp_path: Path) -> None:
        target = tmp_path / "folder"
        target.mkdir()
        (target / "kept.txt").write_text("kept", encoding="utf-8")

        with pytest.raises(SERuleFileUnwritableError):
            RuleText().write(target, "text\n")

        assert (target / "kept.txt").read_text(encoding="utf-8") == "kept"
        assert not Path(str(target) + RuleText.TEMPORARY_SUFFIX).exists()

    def test_remove_deletes_a_file_and_ignores_a_missing_one(self, tmp_path: Path) -> None:
        path = tmp_path / "a.md"
        path.write_text("x", encoding="utf-8")
        rule_text = RuleText()

        rule_text.remove(path)
        rule_text.remove(path)

        assert not path.exists()
