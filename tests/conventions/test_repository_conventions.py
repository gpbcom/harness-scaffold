from __future__ import annotations

from pathlib import Path

import pytest

from tests.conventions.catalog.convention_rule import ConventionRule
from tests.conventions.catalog.rule_catalog import RuleCatalog


class TestRepositoryConventions:
    ROOT = Path(__file__).resolve().parents[2]
    RULES = RuleCatalog().rules()

    @pytest.mark.parametrize("rule", RULES, ids=lambda rule: rule.rule_id)
    def test_the_repository_breaks_no_rule(self, rule: ConventionRule) -> None:
        assert rule.scanner(self.ROOT).breaches() == []

    def test_every_rule_has_its_own_id(self) -> None:
        ids = RuleCatalog().rule_ids()
        assert len(ids) == len(set(ids))
