from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering
from hscaffold.module.adoption.pipeline.owner.owner import CodeOwnerRuleReader


class TestCodeOwnerRuleReader:
    def test_each_line_with_a_pattern_and_owners_gives_one_rule_with_its_line(self, tmp_path: Path) -> None:
        text = "# Owners\n\ndocs/ @acme/docs\n* @acme/core @acme/lead\n"
        (tmp_path / "CODEOWNERS").write_text(text, encoding="utf-8")
        reader = CodeOwnerRuleReader(tmp_path, RuleNumbering([]))
        rules, gaps = reader.read([FileFinding(path="CODEOWNERS")])
        assert gaps == []
        assert [rule.id for rule in rules] == ["AR-01", "AR-02"]
        assert [rule.statement for rule in rules] == [
            "Changes under `docs/` are reviewed by @acme/docs.",
            "Changes under `*` are reviewed by @acme/core, @acme/lead.",
        ]
        assert [rule.enforcers for rule in rules] == [["CODEOWNERS docs/"], ["CODEOWNERS *"]]
        assert [rule.sources[0].line_start for rule in rules] == [3, 4]
        for rule in rules:
            assert rule.origin == ExtractedRuleOrigin.CODEOWNERS
            assert rule.enforced is True
            assert rule.sources[0].kind == RuleSourceKind.CODEOWNERS
            assert rule.sources[0].path == "CODEOWNERS"
            assert rule.sources[0].read_by == "hscaffold"

    def test_a_pattern_with_no_owner_gives_no_rule(self, tmp_path: Path) -> None:
        (tmp_path / "CODEOWNERS").write_text("docs/\n", encoding="utf-8")
        reader = CodeOwnerRuleReader(tmp_path, RuleNumbering([]))
        assert reader.read([FileFinding(path="CODEOWNERS")]) == ([], [])

    def test_section_headers_are_skipped(self, tmp_path: Path) -> None:
        (tmp_path / "CODEOWNERS").write_text("[Docs]\ndocs/ @acme/docs\n", encoding="utf-8")
        rules, _ = CodeOwnerRuleReader(tmp_path, RuleNumbering([])).read([FileFinding(path="CODEOWNERS")])
        assert [rule.sources[0].line_start for rule in rules] == [2]
