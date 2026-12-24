from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.install.rule.rule import AdoptedRuleFiles
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.rule.index.page.page import RulePageFile


class TestAdoptedRuleFiles:
    def config(self, rules: Optional[RulesConfig] = None) -> HarnessConfig:
        config = HarnessConfigFile().validate(
            {
                "project": {"name": "shop"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        return config.model_copy(update={"rules": rules})

    def rule(
        self,
        rule_id: str = "AR-04",
        status: ExtractedRuleStatus = ExtractedRuleStatus.CONFIRMED,
        statement: str = "Lines are at most 120 characters. Longer ones are wrapped.",
        enforcers: Optional[List[str]] = None,
    ) -> ExtractedRule:
        sources = [
            RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", line_start=12, read_by="python"),
            RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path="docs/CLAUDE.md", line_start=3, read_by="claude-code"),
        ]
        return ExtractedRule(
            id=rule_id,
            statement=statement,
            origin=ExtractedRuleOrigin.LINTER,
            status=status,
            sources=sources,
            enforcers=enforcers or [],
        )

    def test_a_harness_id_has_no_leading_zero(self, tmp_path: Path) -> None:
        assert AdoptedRuleFiles(tmp_path).harness_id(self.rule("AR-04")) == "AR-4"

    def test_no_rule_gives_no_file(self, tmp_path: Path) -> None:
        assert AdoptedRuleFiles(tmp_path).render(self.config(), []).texts == {}

    @pytest.mark.parametrize(
        "status",
        [ExtractedRuleStatus.EXTRACTED, ExtractedRuleStatus.PROPOSED, ExtractedRuleStatus.REJECTED],
    )
    def test_a_rule_that_was_not_kept_gives_no_file(self, tmp_path: Path, status: ExtractedRuleStatus) -> None:
        assert AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule(status=status)]).texts == {}

    @pytest.mark.parametrize("status", [ExtractedRuleStatus.CONFIRMED, ExtractedRuleStatus.EDITED])
    def test_a_kept_rule_gives_the_index_its_page_and_the_registry(
        self, tmp_path: Path, status: ExtractedRuleStatus
    ) -> None:
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule(status=status)]).texts
        settings = RulesConfig()
        assert sorted(files) == sorted([settings.index_path, f"{settings.pages_dir}/AR-4.md", settings.registry_path])

    def test_the_paths_of_the_rules_section_are_used(self, tmp_path: Path) -> None:
        settings = RulesConfig.model_validate(
            {"index-path": "law/index.md", "pages-dir": "law/pages", "registry-path": "law/enforced.json"}
        )
        files = AdoptedRuleFiles(tmp_path).render(self.config(settings), [self.rule()]).texts
        assert sorted(files) == ["law/enforced.json", "law/index.md", "law/pages/AR-4.md"]

    def test_the_paths_are_relative_with_forward_slashes(self, tmp_path: Path) -> None:
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule()]).texts
        assert files
        assert all("\\" not in path and not Path(path).is_absolute() for path in files)

    def test_the_index_titles_a_rule_by_its_first_sentence(self, tmp_path: Path) -> None:
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule()]).texts
        index = files[RulesConfig().index_path]
        entries = RuleIndexFile(tmp_path).parse_entries(index, "index")
        assert [(entry.id, entry.title) for entry in entries] == [("AR-4", "Lines are at most 120 characters")]
        assert "](pages/AR-4.md)" in index

    def test_the_existing_index_is_kept_and_the_missing_rules_appended(self, tmp_path: Path) -> None:
        index_path = tmp_path / RulesConfig().index_path
        index_path.parent.mkdir(parents=True)
        existing = '# Our rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Test first.** Write the test.\n'
        index_path.write_text(existing, encoding="utf-8")
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule()]).texts
        index = files[RulesConfig().index_path]
        assert index.startswith(existing)
        assert [entry.id for entry in RuleIndexFile(tmp_path).parse_entries(index, "index")] == ["RULE-1", "AR-4"]
        assert index_path.read_text(encoding="utf-8") == existing

    def test_a_rule_already_in_the_index_is_not_listed_twice(self, tmp_path: Path) -> None:
        index_path = tmp_path / RulesConfig().index_path
        index_path.parent.mkdir(parents=True)
        first = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule()]).texts[RulesConfig().index_path]
        index_path.write_text(first, encoding="utf-8")
        second = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule()]).texts[RulesConfig().index_path]
        assert second == first

    def test_the_page_states_the_rule_and_cites_each_source(self, tmp_path: Path) -> None:
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule()]).texts
        page = files[f"{RulesConfig().pages_dir}/AR-4.md"]
        assert RulePageFile().missing_parts(page) == []
        assert "Lines are at most 120 characters. Longer ones are wrapped." in page
        assert "pyproject.toml:12" in page
        assert "docs/CLAUDE.md:3" in page

    def test_the_page_of_a_rule_with_no_enforcer_says_it_is_unenforced(self, tmp_path: Path) -> None:
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule()]).texts
        assert "unenforced" in files[f"{RulesConfig().pages_dir}/AR-4.md"].lower()

    def test_the_page_names_the_enforcers_of_a_rule(self, tmp_path: Path) -> None:
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule(enforcers=["ruff"])]).texts
        page = files[f"{RulesConfig().pages_dir}/AR-4.md"]
        assert "ruff" in page
        assert "unenforced" not in page.lower()

    def test_the_registry_lists_each_kept_rule_with_no_enforcer_entry(self, tmp_path: Path) -> None:
        rules = [self.rule(enforcers=["ruff"]), self.rule("AR-12", statement="Run the tests.")]
        files = AdoptedRuleFiles(tmp_path).render(self.config(), rules).texts
        registry = EnforcementRegistryFile().parse(files[RulesConfig().registry_path], "registry")
        assert registry.rule_ids == ["AR-4", "AR-12"]
        assert [registry.enforcers(rule_id) for rule_id in registry.rule_ids] == [[], []]

    def test_a_rejected_rule_beside_a_kept_one_is_left_out(self, tmp_path: Path) -> None:
        rejected = self.rule("AR-05", status=ExtractedRuleStatus.REJECTED, statement="Never test.")
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule(), rejected]).texts
        assert f"{RulesConfig().pages_dir}/AR-5.md" not in files
        assert all("Never test" not in text for text in files.values())

    def test_nothing_is_written_to_the_project(self, tmp_path: Path) -> None:
        files = AdoptedRuleFiles(tmp_path).render(self.config(), [self.rule()]).texts
        assert files
        assert list(tmp_path.iterdir()) == []
