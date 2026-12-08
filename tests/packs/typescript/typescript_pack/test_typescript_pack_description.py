from __future__ import annotations

from typing import List

import pytest

from hscaffold.models.language_packs.descriptions.description import PackDescription
from hscaffold.models.language_packs.rules.rule import PackRule
from hscaffold.packs.typescript.typescript_pack import TypeScriptPack


class TestTypeScriptPackDescription:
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
    CONFIG_FILES: List[str] = [
        "eslint.config.*",
        ".prettierrc",
        ".prettierrc.json",
        ".prettierrc.yaml",
        ".prettierrc.yml",
        "tsconfig.json",
        "tsconfig.*.json",
    ]

    def test_describe_equals_the_pinned_description(self) -> None:
        expected = PackDescription(
            id="typescript",
            name="TypeScript",
            extensions=[".ts", ".tsx", ".mts", ".cts", ".vue"],
            interface_version="1",
            toolchains=["default", "npm", "jest"],
        )
        assert TypeScriptPack().describe() == expected

    def test_the_default_toolchain_comes_first(self) -> None:
        assert TypeScriptPack().describe().toolchains[0] == "default"

    def test_config_files_are_the_pinned_patterns(self) -> None:
        assert TypeScriptPack().config_files() == self.CONFIG_FILES

    def test_rules_are_the_pinned_rules(self) -> None:
        assert TypeScriptPack().rules() == self.RULES
        assert TypeScriptPack().rules() == list(TypeScriptPack.RULES)

    @pytest.mark.parametrize("kind", ["planner", "worker", "reviewer"])
    def test_every_kind_of_agent_gets_non_empty_instructions(self, kind: str) -> None:
        lines = TypeScriptPack().agent_instructions(kind)
        assert lines
        assert all(isinstance(line, str) and line for line in lines)

    @pytest.mark.parametrize("command", ["pnpm run lint", "pnpm run typecheck", "pnpm run test"])
    def test_the_worker_instructions_name_the_commands(self, command: str) -> None:
        assert any(command in line for line in TypeScriptPack().agent_instructions("worker"))

    @pytest.mark.parametrize("kind", ["coding", ""])
    def test_an_unknown_kind_gives_nothing(self, kind: str) -> None:
        assert TypeScriptPack().agent_instructions(kind) == []
