from __future__ import annotations

from typing import List, Tuple

import pytest

from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.typescript.toolchain.toolchain import TypeScriptToolchain
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.exception import SELanguagePackToolchainUnknownError
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand

HEAVY = CostClass.HEAVY
LIGHT = CostClass.LIGHT

PNPM = [
    ("install", ["pnpm", "install"], HEAVY),
    ("format", ["pnpm", "exec", "prettier", "--write", "."], LIGHT),
    ("lint", ["pnpm", "run", "lint"], LIGHT),
    ("typecheck", ["pnpm", "run", "typecheck"], LIGHT),
    ("test", ["pnpm", "run", "test"], HEAVY),
    ("e2e", ["pnpm", "exec", "playwright", "test"], HEAVY),
]
NPM = [
    ("install", ["npm", "install"], HEAVY),
    ("format", ["npx", "prettier", "--write", "."], LIGHT),
    ("lint", ["npm", "run", "lint"], LIGHT),
    ("typecheck", ["npm", "run", "typecheck"], LIGHT),
    ("test", ["npm", "run", "test"], HEAVY),
    ("e2e", ["npx", "playwright", "test"], HEAVY),
]
EXPECTED = {"default": PNPM, "jest": PNPM, "npm": NPM}


def commands(rows: List[Tuple[str, List[str], CostClass]]) -> List[ToolchainCommand]:
    return [ToolchainCommand(name=n, arguments=a, working_folder=".", cost_class=c) for n, a, c in rows]


def config() -> HarnessConfig:
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": ["typescript"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
    )


class TestTypeScriptToolchain:
    def test_the_toolchains_are_default_npm_and_jest_in_that_order(self) -> None:
        assert TypeScriptToolchain().names() == ["default", "npm", "jest"]

    @pytest.mark.parametrize("toolchain", ["default", "npm", "jest"])
    def test_each_toolchain_holds_the_pinned_commands_in_order(self, toolchain: str) -> None:
        assert TypeScriptToolchain().commands_of(toolchain) == commands(EXPECTED[toolchain])

    @pytest.mark.parametrize("toolchain", ["default", "npm", "jest"])
    def test_each_toolchain_holds_every_command_name_and_e2e(self, toolchain: str) -> None:
        names = [command.name for command in TypeScriptToolchain().commands_of(toolchain)]
        assert set(LanguagePack.COMMAND_NAMES) | {"e2e"} <= set(names)

    @pytest.mark.parametrize("toolchain", ["yarn", "Default", ""])
    def test_an_undeclared_toolchain_is_refused(self, toolchain: str) -> None:
        with pytest.raises(SELanguagePackToolchainUnknownError) as raised:
            TypeScriptToolchain().commands_of(toolchain)
        error = raised.value
        assert error.pack_id == "typescript"
        assert repr(toolchain) in str(error)
        for declared in ("default", "npm", "jest"):
            assert declared in str(error)

    @pytest.mark.parametrize(
        "path",
        [
            "src/app.ts",
            "src/App.tsx",
            "src/App.vue",
            "package.json",
            "tsconfig.app.json",
            "eslint.config.js",
            "frontend/app/package.json",
            "frontend/app/eslint.config.js",
            "frontend\\app\\src\\main.ts",
            "frontend\\app\\package.json",
        ],
    )
    def test_a_changed_typescript_path_gives_lint_typecheck_and_test(self, path: str) -> None:
        toolchain = TypeScriptToolchain()
        expected = toolchain.commands_of("default")[2:5]
        assert [c.name for c in expected] == ["lint", "typecheck", "test"]
        assert toolchain.checks_of([path]) == expected

    @pytest.mark.parametrize(
        "paths",
        [["README.md"], ["main.py"], ["node_modules/pkg/index.ts"], ["a\\node_modules\\x.ts"], []],
    )
    def test_other_changed_paths_give_no_check(self, paths: List[str]) -> None:
        assert TypeScriptToolchain().checks_of(paths) == []

    def test_one_counting_path_among_others_gives_the_checks(self) -> None:
        assert len(TypeScriptToolchain().checks_of(["README.md", "src/app.ts"])) == 3

    @pytest.mark.parametrize("path", ["src/app.ts", "src/App.vue"])
    def test_a_hook_formats_and_lints_the_edited_file_only(self, path: str) -> None:
        assert TypeScriptToolchain().hooks_of(path) == [
            ToolchainCommand(name="format", arguments=["pnpm", "exec", "prettier", "--write", path]),
            ToolchainCommand(name="lint", arguments=["pnpm", "exec", "eslint", path]),
        ]

    def test_a_hook_gives_back_a_windows_path_with_slashes(self) -> None:
        hooks = TypeScriptToolchain().hooks_of("src\\app.ts")
        assert hooks[0].arguments[-1] == "src/app.ts"
        assert hooks[1].arguments[-1] == "src/app.ts"

    @pytest.mark.parametrize("path", ["notes.txt", "main.py", "index.js"])
    def test_a_hook_ignores_other_files(self, path: str) -> None:
        assert TypeScriptToolchain().hooks_of(path) == []

    def test_the_ci_steps_state_node_and_pnpm_versions(self) -> None:
        rows = [
            ("install", ["pnpm", "install"]),
            ("lint", ["pnpm", "run", "lint"]),
            ("typecheck", ["pnpm", "run", "typecheck"]),
            ("test", ["pnpm", "run", "test"]),
            ("build", ["pnpm", "run", "build"]),
            ("playwright-browsers", ["pnpm", "exec", "playwright", "install", "--with-deps", "chromium"]),
            ("e2e", ["pnpm", "exec", "playwright", "test"]),
        ]
        versions = [TextEntry(key="node", value="22"), TextEntry(key="pnpm", value="10")]
        expected = [CiStep(name=n, arguments=a, tool_versions=versions, working_folder=".") for n, a in rows]
        assert TypeScriptToolchain().steps_of(config()) == expected

    def test_two_calls_on_the_same_input_give_equal_answers(self) -> None:
        toolchain = TypeScriptToolchain()
        assert toolchain.names() == toolchain.names()
        for name in toolchain.names():
            assert toolchain.commands_of(name) == toolchain.commands_of(name)
        assert toolchain.checks_of(["src/a.ts"]) == toolchain.checks_of(["src/a.ts"])
        assert toolchain.hooks_of("src/a.ts") == toolchain.hooks_of("src/a.ts")
        assert toolchain.steps_of(config()) == toolchain.steps_of(config())
