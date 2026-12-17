from __future__ import annotations

from pathlib import Path

import pytest

from tests.convention.catalog.rule import ConventionRule
from tests.convention.catalog.rule_catalog import RuleCatalog


class TestNewPackage:
    RULES = RuleCatalog().rules()
    NEW_PACKAGES = (
        "src/hscaffold/core/brand",
        "src/hscaffold/core/brand/nested/deeper",
        "src/hscaffold/module/brand",
        "src/hscaffold/extension/pack/brand",
        "src/hscaffold/extension/adapter/git/brand",
        "src/hscaffold/extension/adapter/kind/brand",
    )

    @pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
    def test_a_new_empty_package_passes_with_no_change_to_the_tests(self, rule: ConventionRule, tmp_path: Path) -> None:
        for package in self.NEW_PACKAGES:
            (tmp_path / package).mkdir(parents=True)
            (tmp_path / package / "__init__.py").write_text("", encoding="utf-8")
        assert rule.scanner(tmp_path).breaches() == []
