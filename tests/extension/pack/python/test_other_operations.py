from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.linter.linter import PythonLinter
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnreadableError


class TestPythonPackOtherOperations:
    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def test_recognise_finds_nothing_in_an_empty_folder(self, tmp_path: Path) -> None:
        pack = PythonPack()
        assert pack.recognise(tmp_path) is None
        assert pack.recognise(tmp_path) == pack.recognise(tmp_path)
        assert list(tmp_path.iterdir()) == []

    def test_recognise_finds_the_root_in_a_folder_with_a_pyproject_and_changes_nothing(self, tmp_path: Path) -> None:
        (tmp_path / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")
        before = sorted(path.name for path in tmp_path.iterdir())
        recognition = PythonPack().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["."]
        assert sorted(path.name for path in tmp_path.iterdir()) == before
        assert (tmp_path / "pyproject.toml").read_text(encoding="utf-8") == "[project]\nname = 'demo'\n"

    @pytest.mark.parametrize("changed_paths", [["src/demo/app.py"], []])
    def test_checks_give_nothing(self, changed_paths: List[str]) -> None:
        pack = PythonPack()
        assert pack.checks(changed_paths) == []
        assert pack.checks(changed_paths) == pack.checks(changed_paths)

    @pytest.mark.parametrize("path", ["src/demo/app.py", "README.md"])
    def test_hook_commands_give_nothing(self, path: str) -> None:
        pack = PythonPack()
        assert pack.hook_commands(path) == []
        assert pack.hook_commands(path) == pack.hook_commands(path)

    def _config_with(self, languages: List[Union[str, Dict[str, str]]]) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": languages,
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    @pytest.mark.parametrize(
        ("languages", "toolchain"),
        [
            (["python"], "default"),
            ([{"id": "python", "toolchain": "poetry"}], "poetry"),
            ([{"id": "python", "toolchain": "default"}], "default"),
            (["typescript"], "default"),
        ],
    )
    def test_ci_steps_are_install_lint_typecheck_test_in_order(
        self, languages: List[Union[str, Dict[str, str]]], toolchain: str
    ) -> None:
        steps = PythonPack().ci_steps(self._config_with(languages))
        assert [step.name for step in steps] == ["install", "lint", "typecheck", "test"]

    @pytest.mark.parametrize(
        ("languages", "toolchain"),
        [
            (["python"], "default"),
            ([{"id": "python", "toolchain": "poetry"}], "poetry"),
            (["typescript"], "default"),
        ],
    )
    def test_ci_steps_take_the_arguments_of_the_command_of_the_same_name(
        self, languages: List[Union[str, Dict[str, str]]], toolchain: str
    ) -> None:
        steps = PythonPack().ci_steps(self._config_with(languages))
        assert steps
        assert [step.arguments for step in steps] == [
            list(PythonPack.TOOLCHAINS[toolchain][step.name]) for step in steps
        ]

    @pytest.mark.parametrize(
        ("languages", "toolchain"),
        [
            (["python"], "default"),
            ([{"id": "python", "toolchain": "poetry"}], "poetry"),
            (["typescript"], "default"),
        ],
    )
    def test_ci_steps_carry_the_tool_versions_of_their_toolchain(
        self, languages: List[Union[str, Dict[str, str]]], toolchain: str
    ) -> None:
        steps = PythonPack().ci_steps(self._config_with(languages))
        assert steps
        assert all(step.model_dump()["tool_versions"] == PythonPack.TOOL_VERSIONS[toolchain] for step in steps)

    def test_the_tool_versions_are_those_of_the_interface(self) -> None:
        assert PythonPack.TOOL_VERSIONS == {
            "default": {"python": "3.11", "uv": "0.12"},
            "poetry": {"python": "3.11", "poetry": "2"},
        }

    def test_ci_steps_run_in_the_root_folder(self) -> None:
        steps = PythonPack().ci_steps(self._config())
        assert steps
        assert {step.working_folder for step in steps} == {"."}

    def test_ci_steps_have_no_format_step(self) -> None:
        steps = PythonPack().ci_steps(self._config())
        assert "format" not in [step.name for step in steps]

    def test_ci_steps_are_the_same_each_time(self) -> None:
        pack = PythonPack()
        config = self._config()
        assert pack.ci_steps(config)
        assert pack.ci_steps(config) == pack.ci_steps(config)

    def test_config_files_give_the_patterns_of_the_linter_in_order(self) -> None:
        pack = PythonPack()
        assert pack.config_files() == list(PythonLinter.PATTERNS)
        assert pack.config_files() == pack.config_files()

    def test_rules_are_those_of_the_catalogue(self) -> None:
        pack = PythonPack()
        assert pack.rules() == PythonPack().catalog.rules()
        assert pack.rules()
        assert pack.rules() == pack.rules()

    def test_read_settings_refuses_a_pyproject_that_does_not_exist(self, tmp_path: Path) -> None:
        file = tmp_path / "pyproject.toml"
        with pytest.raises(SELanguagePackSettingsUnreadableError):
            PythonPack().read_settings(file)
        assert not file.exists()

    def test_read_settings_gives_the_line_length_of_a_pyproject_and_changes_nothing(self, tmp_path: Path) -> None:
        file = tmp_path / "pyproject.toml"
        file.write_text("[tool.ruff]\nline-length = 100\n", encoding="utf-8")
        settings = PythonPack().read_settings(file)
        assert [(setting.statement, setting.line) for setting in settings] == [("Lines are at most 100 characters.", 2)]
        assert file.read_text(encoding="utf-8") == "[tool.ruff]\nline-length = 100\n"

    @pytest.mark.parametrize("kind", ["planner", "worker", "reviewer", "no-such-kind"])
    def test_agent_instructions_give_nothing_for_every_kind(self, kind: str) -> None:
        pack = PythonPack()
        assert pack.agent_instructions(kind) == []
        assert pack.agent_instructions(kind) == pack.agent_instructions(kind)

    def test_scan_gives_a_route_item_for_a_fastapi_route(self) -> None:
        source = '@app.get("/items")\ndef list_items():\n    return []\n'
        items = PythonPack().scan("src/demo/app.py", source)
        assert [(item.kind, item.name, item.file, item.line) for item in items] == [
            (CodeItemKind.ROUTE, "GET /items", "src/demo/app.py", 1)
        ]

    def test_scan_gives_nothing_for_a_plain_function(self) -> None:
        assert PythonPack().scan("src/demo/app.py", "def f() -> None: ...") == []

    def test_scan_gives_a_gap_for_broken_source_and_never_raises(self) -> None:
        pack = PythonPack()
        items = pack.scan("broken.py", "<<<")
        assert [item.kind for item in items] == [CodeItemKind.GAP]
        assert items == pack.scan("broken.py", "<<<")

    def test_scanned_kinds_are_event_job_route_screen_state(self) -> None:
        assert PythonPack().scanned_kinds() == [
            CodeItemKind.EVENT,
            CodeItemKind.JOB,
            CodeItemKind.ROUTE,
            CodeItemKind.SCREEN,
            CodeItemKind.STATE,
        ]
