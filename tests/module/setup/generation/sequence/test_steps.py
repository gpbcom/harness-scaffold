from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.setup.step.enums import SetupStepState
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence

DEFAULT_IDS = [
    "git-init",
    "skeleton:python",
    "module:tickets",
    "module:specs",
    "module:board",
    "module:rules",
    "harness:claude-code:project",
    "ci:github",
    "verify",
]


class TestSequenceSteps:
    def _config(self, modules: Optional[Dict[str, bool]] = None, host: str = "github") -> HarnessConfig:
        modules_json: Dict[str, JsonValue] = {"qa": False}
        for name, value in (modules or {}).items():
            modules_json[name] = value
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": ["python"],
                "git": {"host": host, "main-branch": "main", "development-branch": "develop"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "modules": modules_json,
            }
        )

    def _ids(self, steps: List[SetupStep]) -> List[str]:
        return [step.id for step in steps]

    def test_the_steps_follow_the_order_of_the_use_case(self) -> None:
        assert self._ids(SetupSequence(Path.cwd()).steps(self._config())) == DEFAULT_IDS

    def test_the_orders_run_from_one_and_every_step_is_pending(self) -> None:
        steps = SetupSequence(Path.cwd()).steps(self._config())
        assert [step.order for step in steps] == list(range(1, 10))
        assert {step.state for step in steps} == {SetupStepState.PENDING}

    def test_the_titles_are_the_ones_of_the_progress_screen(self) -> None:
        steps = SetupSequence(Path.cwd()).steps(self._config())
        assert [step.title for step in steps] == [
            "Git repository",
            f"{PythonPack().describe().name} skeleton",
            "Module: tickets",
            "Module: specs",
            "Module: board",
            "Module: rules",
            f"{ClaudeCodeAdapter.DISPLAY_NAME} (project)",
            "CI for github",
            "Verify",
        ]

    def test_the_skeleton_step_lists_the_sorted_target_paths_of_the_pack(self) -> None:
        config = self._config()
        expected = sorted({file.target_path for file in PythonPack().skeleton(config, ["."])})
        step = SetupSequence(Path.cwd()).steps(config)[1]
        assert expected
        assert step.files == expected

    def test_the_harness_step_lists_the_sorted_paths_of_the_adapter_files(self) -> None:
        config = self._config()
        expected = sorted({spec.path for spec in ClaudeCodeAdapter().files(config, AiToolScope.PROJECT)})
        step = SetupSequence(Path.cwd()).steps(config)[6]
        assert expected
        assert step.files == expected

    @pytest.mark.parametrize("index", [0, 2, 3, 4, 5, 8])
    def test_the_other_steps_write_no_file(self, index: int) -> None:
        assert SetupSequence(Path.cwd()).steps(self._config())[index].files == []

    def test_the_ci_step_lists_the_workflow_of_the_host(self) -> None:
        step = SetupSequence(Path.cwd()).steps(self._config())[7]
        assert step.id == "ci:github"
        assert step.files == [".github/workflows/ci.yml"]

    @pytest.mark.parametrize(
        ("host", "files"),
        [
            ("github", [".github/workflows/ci.yml"]),
            ("gitlab", [".gitlab-ci.yml"]),
            ("bitbucket", ["bitbucket-pipelines.yml"]),
            ("plain", []),
        ],
    )
    def test_the_ci_step_lists_the_pipeline_file_of_each_host(self, host: str, files: List[str]) -> None:
        config = self._config(host=host)
        step = next(item for item in SetupSequence(Path.cwd()).steps(config) if item.id.startswith("ci:"))
        assert step.id == f"ci:{host}"
        assert step.title == f"CI for {host}"
        assert step.files == files

    def test_the_qa_module_adds_a_step_after_the_rules_step(self) -> None:
        ids = self._ids(SetupSequence(Path.cwd()).steps(self._config({"qa": True})))
        assert ids == [*DEFAULT_IDS[:6], "module:qa", *DEFAULT_IDS[6:]]

    def test_every_module_off_gives_no_module_step(self) -> None:
        off = {"tickets": False, "specs": False, "board": False, "rules": False, "qa": False}
        ids = self._ids(SetupSequence(Path.cwd()).steps(self._config(off)))
        assert ids == ["git-init", "skeleton:python", "harness:claude-code:project", "ci:github", "verify"]

    def test_two_calls_give_equal_steps(self) -> None:
        sequence = SetupSequence(Path.cwd())
        config = self._config()
        assert sequence.steps(config) == sequence.steps(config)

    def test_planning_writes_nothing(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        SetupSequence(Path.cwd()).steps(self._config())
        assert sorted(tmp_path.rglob("*")) == []

    @pytest.mark.parametrize("toolchain", ["npm", "jest"])
    def test_a_selected_typescript_toolchain_lists_the_files_the_render_writes(self, toolchain: str) -> None:
        config = HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": [{"id": "typescript", "toolchain": toolchain}],
                "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "modules": {"qa": False},
            }
        )
        pack = TypeScriptPack()
        expected = sorted({file.target_path for file in pack.toolchain_skeleton(config, ["."], toolchain)})
        step = SetupSequence(Path.cwd()).steps(config)[1]
        assert step.id == "skeleton:typescript"
        assert step.files == expected
        assert step.files != sorted({file.target_path for file in pack.skeleton(config, ["."])})
