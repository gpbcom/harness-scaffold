from __future__ import annotations

from pathlib import Path

import pytest

from tests.convention.base.fixture_tree import FixtureTree
from tests.convention.catalog.rule import ConventionRule
from tests.convention.catalog.rule_catalog import RuleCatalog


class TestBrokenFixtures:
    RULES = RuleCatalog().rules()

    @pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
    def test_a_broken_fixture_fails_its_rule_once_and_names_the_file(
        self, rule: ConventionRule, tmp_path: Path
    ) -> None:
        for fixture, culprit in rule.cases():
            root = FixtureTree().materialise(fixture, tmp_path / fixture)
            breaches = rule.scanner(root).breaches()
            assert len(breaches) == 1, (fixture, breaches)
            assert culprit in breaches[0], (fixture, breaches)
            assert rule.culprit in breaches[0], (fixture, breaches)

    @pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
    def test_a_rule_with_forms_keeps_its_broken_files_in_its_form_folders(self, rule: ConventionRule) -> None:
        if not rule.forms:
            return
        folder = FixtureTree.FOLDER / rule.rule_id
        names = [form.name for form in rule.forms]
        assert len(names) == len(set(names)), names
        assert {path.name for path in folder.iterdir() if path.is_dir()} == set(names)
        for broken in folder.rglob("*.txt"):
            parts = broken.relative_to(folder).parts
            assert len(parts) > 1, broken
            assert parts[0] in names, broken

    @pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
    def test_a_clean_fixture_breaks_no_rule(self, rule: ConventionRule, tmp_path: Path) -> None:
        root = FixtureTree().materialise("clean", tmp_path)
        assert rule.scanner(root).breaches() == []

    def test_every_fixture_folder_belongs_to_a_rule(self) -> None:
        folders = {path.name for path in FixtureTree.FOLDER.iterdir() if path.is_dir()}
        assert folders == set(RuleCatalog().rule_ids()) | {"clean"}
