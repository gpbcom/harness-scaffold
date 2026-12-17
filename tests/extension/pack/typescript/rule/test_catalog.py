from __future__ import annotations

from typing import List

from hscaffold.extension.pack.typescript.rule.catalog import TypeScriptRuleCatalog
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.rule.rule import PackRule


class TestTypeScriptRuleCatalog:
    RULES: List[PackRule] = [
        PackRule(
            name="typescript-strict",
            statement="TypeScript compiles in strict mode with no type error.",
            enforcers=["pnpm run typecheck"],
        ),
        PackRule(name="eslint-clean", statement="ESLint reports no error.", enforcers=["pnpm run lint"]),
        PackRule(
            name="prettier-formatted",
            statement="Every file is formatted by Prettier.",
            enforcers=["pnpm exec prettier --check ."],
        ),
        PackRule(name="unit-tests-pass", statement="The unit tests pass.", enforcers=["pnpm run test"]),
        PackRule(
            name="e2e-tests-pass",
            statement="The Playwright end-to-end tests pass.",
            enforcers=["pnpm exec playwright test"],
        ),
    ]

    def test_the_catalogue_file_is_rules_yaml(self) -> None:
        assert TypeScriptRuleCatalog.CATALOG_FILE == "rules.yaml"

    def test_the_five_rules_come_in_order_with_their_statements_and_enforcers(self) -> None:
        assert TypeScriptRuleCatalog().rules() == self.RULES

    def test_the_rule_names_are_in_the_order_of_the_catalogue(self) -> None:
        names = [rule.name for rule in TypeScriptRuleCatalog().rules()]
        assert names == ["typescript-strict", "eslint-clean", "prettier-formatted", "unit-tests-pass", "e2e-tests-pass"]

    def test_the_rules_are_stable_from_one_call_to_the_next(self) -> None:
        catalog = TypeScriptRuleCatalog()
        assert catalog.rules() == catalog.rules()
        assert TypeScriptRuleCatalog().rules() == catalog.rules()

    def test_the_pack_gives_the_rules_of_the_catalogue(self) -> None:
        assert TypeScriptPack().rules() == TypeScriptRuleCatalog().rules()
