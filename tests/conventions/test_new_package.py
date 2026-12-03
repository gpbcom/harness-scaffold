from __future__ import annotations

from pathlib import Path

import pytest

from tests.conventions.catalog.convention_rule import ConventionRule
from tests.conventions.catalog.rule_catalog import RuleCatalog


class TestNewPackage:
    RULES = RuleCatalog().rules()
    NEW_PACKAGES = (
        "src/hscaffold/brand_new",
        "src/hscaffold/brand_new/nested/deeper",
        "src/hscaffold/modules/brand_new",
        "src/hscaffold/packs/brand_new",
        "src/hscaffold/adapters/git/brand_new",
        "src/hscaffold/adapters/brand_kind/brand_new",
    )

    @pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
    def test_a_new_empty_package_passes_with_no_change_to_the_tests(self, rule: ConventionRule, tmp_path: Path) -> None:
        for package in self.NEW_PACKAGES:
            (tmp_path / package).mkdir(parents=True)
            (tmp_path / package / "__init__.py").write_text("", encoding="utf-8")
        assert rule.scanner(tmp_path).breaches() == []
