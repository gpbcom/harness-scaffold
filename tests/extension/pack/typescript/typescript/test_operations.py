from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.extension.pack.exception import (
    SELanguagePackSettingsUnsupportedError,
    SELanguagePackTargetOutsideError,
    SELanguagePackToolchainUnknownError,
)
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand


class TestTypeScriptPackOperations:
    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["typescript"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _arguments(self, commands: List[ToolchainCommand]) -> List[List[str]]:
        return [command.arguments for command in commands]

    def test_the_default_toolchain_runs_pnpm(self) -> None:
        commands = TypeScriptPack().commands("default")
        assert [command.name for command in commands] == ["install", "format", "lint", "typecheck", "test", "e2e"]
        assert self._arguments(commands) == [
            ["pnpm", "install"],
            ["pnpm", "exec", "prettier", "--write", "."],
            ["pnpm", "run", "lint"],
            ["pnpm", "run", "typecheck"],
            ["pnpm", "run", "test"],
            ["pnpm", "exec", "playwright", "test"],
        ]

    def test_the_npm_toolchain_runs_npm_and_npx(self) -> None:
        assert self._arguments(TypeScriptPack().commands("npm")) == [
            ["npm", "install"],
            ["npx", "prettier", "--write", "."],
            ["npm", "run", "lint"],
            ["npm", "run", "typecheck"],
            ["npm", "run", "test"],
            ["npx", "playwright", "test"],
        ]

    def test_the_jest_toolchain_has_the_commands_of_the_default_one(self) -> None:
        pack = TypeScriptPack()
        assert pack.commands("jest") == pack.commands("default")

    def test_an_undeclared_toolchain_is_refused(self) -> None:
        with pytest.raises(SELanguagePackToolchainUnknownError):
            TypeScriptPack().commands("yarn")

    @pytest.mark.parametrize("path", ["src/app.ts", "src/App.vue"])
    def test_hooks_format_and_lint_that_file_only(self, path: str) -> None:
        assert self._arguments(TypeScriptPack().hook_commands(path)) == [
            ["pnpm", "exec", "prettier", "--write", path],
            ["pnpm", "exec", "eslint", path],
        ]

    def test_hooks_give_nothing_for_another_language(self) -> None:
        assert TypeScriptPack().hook_commands("main.py") == []

    def test_checks_run_lint_typecheck_and_test_for_a_typescript_file(self) -> None:
        commands = TypeScriptPack().checks(["src/app.ts"])
        assert self._arguments(commands) == [
            ["pnpm", "run", "lint"],
            ["pnpm", "run", "typecheck"],
            ["pnpm", "run", "test"],
        ]

    def test_checks_give_nothing_for_a_readme(self) -> None:
        assert TypeScriptPack().checks(["README.md"]) == []

    def test_every_ci_step_states_the_node_and_pnpm_versions(self) -> None:
        steps = TypeScriptPack().ci_steps(self._config())
        assert steps
        for step in steps:
            assert step.model_dump()["tool_versions"] == {"node": "22", "pnpm": "10"}

    def test_the_skeleton_is_the_default_toolchain_skeleton(self) -> None:
        pack = TypeScriptPack()
        config = self._config()
        assert pack.skeleton(config, ["."]) == pack.toolchain_skeleton(config, ["."], "default")

    def test_the_jest_skeleton_holds_a_jest_configuration(self) -> None:
        files = TypeScriptPack().toolchain_skeleton(self._config(), ["."], "jest")
        assert "jest.config.cjs" in [file.target_path for file in files]

    def test_a_target_outside_the_project_is_refused(self) -> None:
        with pytest.raises(SELanguagePackTargetOutsideError):
            TypeScriptPack().toolchain_skeleton(self._config(), [".."], "default")

    def test_the_templates_folder_exists_in_the_pack(self) -> None:
        folder = TypeScriptPack().templates_folder()
        assert folder.is_dir()
        assert folder.parts[-5:] == ("hscaffold", "conf", "templates", "pack", "typescript")

    @pytest.mark.parametrize(
        ("name", "text"),
        [
            (
                "eslint.config.js",
                "export default [\n  {\n    rules: {\n      'no-console': 'error',\n    },\n  },\n];\n",
            ),
            (".prettierrc.json", '{\n  "semi": false,\n  "tabWidth": 4\n}\n'),
            ("tsconfig.json", '{\n  "compilerOptions": {\n    "strict": true\n  }\n}\n'),
        ],
    )
    def test_settings_of_a_tool_file_carry_their_file_and_line(self, tmp_path: Path, name: str, text: str) -> None:
        file = tmp_path / name
        file.write_text(text, encoding="utf-8")
        settings = TypeScriptPack().read_settings(file)
        assert settings
        assert {setting.file for setting in settings} == {name}
        assert all(setting.line >= 1 for setting in settings)

    def test_a_vite_configuration_gives_no_settings(self, tmp_path: Path) -> None:
        file = tmp_path / "vite.config.ts"
        file.write_text("export default {};\n", encoding="utf-8")
        assert TypeScriptPack().read_settings(file) == []

    def test_scan_finds_a_class(self) -> None:
        items = TypeScriptPack().scan("src/a.ts", "export class A {}\n")
        assert len(items) == 1
        assert items[0].kind == CodeItemKind.CLASS
        assert items[0].file == "src/a.ts"

    def test_scan_gives_nothing_for_another_file(self) -> None:
        assert TypeScriptPack().scan("sample.txt", "x") == []

    def test_a_tool_file_with_no_reader_is_unsupported(self, tmp_path: Path) -> None:
        file = tmp_path / ".eslintrc.js"
        file.write_text("module.exports = {};\n", encoding="utf-8")
        with pytest.raises(SELanguagePackSettingsUnsupportedError):
            TypeScriptPack().read_settings(file)

    def test_the_pack_reads_settings_through_its_linter(self) -> None:
        pack = TypeScriptPack()
        assert pack.config_files() == pack.linter.config_files()
