from __future__ import annotations

from pathlib import Path

import pytest

from tests.conventions.base.fixture_tree import FixtureTree
from tests.conventions.catalog.convention_rule import ConventionRule
from tests.conventions.catalog.rule_catalog import RuleCatalog


class TestBrokenFixtures:
    RULES = RuleCatalog().rules()

    @pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
    def test_a_broken_fixture_fails_its_rule_once_and_names_the_file(
        self, rule: ConventionRule, tmp_path: Path
    ) -> None:
        root = FixtureTree().materialise(rule.rule_id, tmp_path)
        breaches = rule.scanner(root).breaches()
        assert len(breaches) == 1, breaches
        assert rule.culprit in breaches[0], breaches

    @pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
    def test_a_clean_fixture_breaks_no_rule(self, rule: ConventionRule, tmp_path: Path) -> None:
        root = FixtureTree().materialise("clean", tmp_path)
        assert rule.scanner(root).breaches() == []

    def test_every_fixture_folder_belongs_to_a_rule(self) -> None:
        folders = {path.name for path in FixtureTree.FOLDER.iterdir() if path.is_dir()}
        assert folders == set(RuleCatalog().rule_ids()) | {"clean"}
