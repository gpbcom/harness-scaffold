from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.antigravity.rule.check import AntigravityRuleCheck


class TestAntigravityRuleCheck:
    def _write(self, root: Path, relative: str, content: str) -> Path:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as handle:
            handle.write(content)
        return path

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {str(p.relative_to(root)): (p.read_bytes() if p.is_file() else b"") for p in sorted(root.rglob("*"))}

    def test_a_missing_rules_folder_gives_nothing(self, tmp_path: Path) -> None:
        assert AntigravityRuleCheck().unread_rules(tmp_path) == []

    def test_an_empty_rules_folder_gives_nothing(self, tmp_path: Path) -> None:
        (tmp_path / ".agents/rules").mkdir(parents=True)
        assert AntigravityRuleCheck().unread_rules(tmp_path) == []

    @pytest.mark.parametrize("content", ["Body only\n", "---\n---\nBody\n", ""])
    def test_a_rule_without_keys_is_not_listed(self, tmp_path: Path, content: str) -> None:
        self._write(tmp_path, ".agents/rules/style.md", content)
        assert AntigravityRuleCheck().unread_rules(tmp_path) == []

    def test_a_rule_with_a_key_is_listed(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".agents/rules/style.md", "---\ntrigger: always\n---\nBody")
        assert AntigravityRuleCheck().unread_rules(tmp_path) == [".agents/rules/style.md"]

    @pytest.mark.parametrize(
        "content",
        [
            "---\ntrigger: always\nBody",
            "---\nkey: [unclosed\n---\nBody",
            "---\n- one\n- two\n---\nBody",
        ],
        ids=["unclosed", "invalid-yaml", "yaml-list"],
    )
    def test_a_broken_front_matter_is_listed(self, tmp_path: Path, content: str) -> None:
        self._write(tmp_path, ".agents/rules/style.md", content)
        assert AntigravityRuleCheck().unread_rules(tmp_path) == [".agents/rules/style.md"]

    def test_a_byte_order_mark_is_judged_like_the_plain_file(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".agents/rules/bom.md", "﻿---\ntrigger: always\n---\nBody")
        self._write(tmp_path, ".agents/rules/bom-plain.md", "﻿Body only")
        assert AntigravityRuleCheck().unread_rules(tmp_path) == [".agents/rules/bom.md"]

    def test_crlf_line_ends_are_judged_like_the_plain_file(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".agents/rules/crlf.md", "---\r\ntrigger: always\r\n---\r\nBody\r\n")
        self._write(tmp_path, ".agents/rules/crlf-empty.md", "---\r\n---\r\nBody\r\n")
        assert AntigravityRuleCheck().unread_rules(tmp_path) == [".agents/rules/crlf.md"]

    def test_several_rules_give_a_sorted_list_of_the_offending_ones(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".agents/rules/zeta.md", "---\na: 1\n---\n")
        self._write(tmp_path, ".agents/rules/team/style.md", "---\na: 1\n---\n")
        self._write(tmp_path, ".agents/rules/alpha.md", "---\na: 1\n---\n")
        self._write(tmp_path, ".agents/rules/fine.md", "Body")
        assert AntigravityRuleCheck().unread_rules(tmp_path) == [
            ".agents/rules/alpha.md",
            ".agents/rules/team/style.md",
            ".agents/rules/zeta.md",
        ]

    def test_files_that_are_not_markdown_are_ignored(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".agents/rules/style.txt", "---\na: 1\n---\n")
        self._write(tmp_path, ".agents/rules/style.yaml", "---\na: 1\n---\n")
        assert AntigravityRuleCheck().unread_rules(tmp_path) == []

    def test_a_file_that_cannot_be_decoded_is_listed(self, tmp_path: Path) -> None:
        path = tmp_path / ".agents/rules/bad.md"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"---\n\xff\xfe\xc3\x28\n---\n")
        assert AntigravityRuleCheck().unread_rules(tmp_path) == [".agents/rules/bad.md"]

    def test_each_listed_file_gives_a_warning_without_its_content(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._write(tmp_path, ".agents/rules/style.md", "---\ntrigger: SECRETTOKEN42\n---\nBody")
        self._write(tmp_path, ".agents/rules/fine.md", "Body")
        with caplog.at_level(logging.DEBUG):
            AntigravityRuleCheck().unread_rules(tmp_path)
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert ".agents/rules/style.md" in warnings[0].getMessage()
        assert "SECRETTOKEN42" not in caplog.text

    def test_the_tree_is_the_same_after_the_check(self, tmp_path: Path) -> None:
        self._write(tmp_path, ".agents/rules/style.md", "---\ntrigger: always\n---\nBody")
        self._write(tmp_path, ".agents/rules/team/fine.md", "Body")
        before = self._snapshot(tmp_path)
        AntigravityRuleCheck().unread_rules(tmp_path)
        assert self._snapshot(tmp_path) == before
