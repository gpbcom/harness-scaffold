from __future__ import annotations

# Standard library imports
import time
from pathlib import Path
from typing import Dict, List, Sequence, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.ai.tool.enums import AiToolId, AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.toolchain.toolchain import PackToolchains
from hscaffold.model.module.setup.summary.clash.clash import SummaryClash
from hscaffold.model.module.setup.summary.enums import SummaryGroupKind, SummaryStep
from hscaffold.model.module.setup.summary.file.group.group import SummaryFileGroup
from hscaffold.module.setup.init.summary.summary import SummaryFlow
from tests.module.setup.init.summary.stand_in_pack import StandInPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet

Language = Union[str, Dict[str, str]]


class TestSummaryBuild:
    def _config(
        self, languages: Sequence[Language] = ("python",), tools: Sequence[str] = ("claude-code",)
    ) -> HarnessConfig:
        languages_json: List[JsonValue] = []
        for language in languages:
            languages_json.append(language if isinstance(language, str) else dict(language))
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": languages_json,
                "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": tool, "scope": "project"} for tool in tools],
                "modules": {"qa": False},
            }
        )

    def _group(self, kind: SummaryGroupKind, source: str, step: SummaryStep, paths: List[str]) -> SummaryFileGroup:
        return SummaryFileGroup(kind=kind, source=source, step=step, paths=paths)

    def _skeleton(self, source: str, paths: List[str]) -> SummaryFileGroup:
        return self._group(SummaryGroupKind.SKELETON, source, SummaryStep.LANGUAGES, paths)

    def test_toolchains_lists_each_pack_with_its_toolchains_default_first(self) -> None:
        packs = StandInPackSet(
            [StandInPack("python", ["uv", "pip"], []), StandInPack("typescript", ["pnpm", "npm"], [])]
        )
        assert SummaryFlow(packs=packs).toolchains(self._config()) == [
            PackToolchains(pack_id="python", toolchains=["uv", "pip"]),
            PackToolchains(pack_id="typescript", toolchains=["pnpm", "npm"]),
        ]

    def test_pack_group_lists_the_skeleton_target_paths(self) -> None:
        pack = StandInPack("python", ["uv"], ["src/app/main.py", "pyproject.toml"])
        group = SummaryFlow().pack_group(pack, self._config(), ["src"])
        assert group.kind == SummaryGroupKind.SKELETON
        assert group.source == "python"
        assert group.step == SummaryStep.LANGUAGES
        assert group.paths == ["src/app/main.py", "pyproject.toml"]

    def test_ai_tool_group_lists_the_paths_of_the_adapter_files(self) -> None:
        config = self._config()
        adapter = ClaudeCodeAdapter()
        tool = config.ai_tools[0]
        group = SummaryFlow().ai_tool_group(adapter, tool, config)
        assert group.kind == SummaryGroupKind.AI_TOOL
        assert group.source == "claude-code"
        assert group.step == SummaryStep.AI_TOOLS
        assert group.paths == [spec.path for spec in adapter.files(config, tool.scope)]
        assert group.paths

    def test_build_puts_the_answers_in_file_order(self) -> None:
        config = self._config(languages=["python", {"id": "typescript", "toolchain": "npm"}])
        summary = SummaryFlow().build(config, Path("/work/acme"), [])
        assert [entry.key for entry in summary.answers] == [
            "project",
            "languages",
            "git",
            "project-management",
            "ai-tools",
            "modules",
        ]
        assert summary.folder == str(Path("/work/acme"))

    def test_the_languages_line_shows_a_non_default_toolchain(self) -> None:
        config = self._config(languages=["python", {"id": "typescript", "toolchain": "npm"}])
        summary = SummaryFlow().build(config, Path("/work/acme"), [])
        assert {entry.key: entry.value for entry in summary.answers}["languages"] == "python, typescript (npm)"

    def test_the_other_answers_are_written_as_the_screen_shows_them(self) -> None:
        summary = SummaryFlow().build(self._config(), Path("/work/acme"), [])
        assert {entry.key: entry.value for entry in summary.answers}["project"] == "acme-api"
        assert {entry.key: entry.value for entry in summary.answers}[
            "git"
        ] == "github, main: main, development: develop"
        assert {entry.key: entry.value for entry in summary.answers}["project-management"] == "none"
        assert {entry.key: entry.value for entry in summary.answers}["ai-tools"] == "claude-code (project)"
        assert {entry.key: entry.value for entry in summary.answers}[
            "modules"
        ] == "on: tickets, specs, board, rules; off: qa"

    def test_no_language_and_no_ai_tool_read_none(self) -> None:
        summary = SummaryFlow().build(self._config(languages=[], tools=[]), Path("/work/acme"), [])
        assert {entry.key: entry.value for entry in summary.answers}["languages"] == "none"
        assert {entry.key: entry.value for entry in summary.answers}["ai-tools"] == "none"

    def test_the_harness_group_comes_last(self) -> None:
        groups = [self._skeleton("python", ["a.py"]), self._skeleton("typescript", ["b.ts"])]
        summary = SummaryFlow().build(self._config(), Path("/work/acme"), groups)
        assert summary.groups[:2] == groups
        last = summary.groups[-1]
        assert last.kind == SummaryGroupKind.HARNESS
        assert last.source == "harness"
        assert last.step == SummaryStep.PROJECT
        assert last.paths == ["harness.yaml"]
        assert len(summary.groups) == 3

    def test_every_file_to_write_is_listed_and_counted(self) -> None:
        config = self._config()
        flow = SummaryFlow()
        pack = StandInPack("python", ["uv"], ["src/main.py", "pyproject.toml"])
        adapter = ClaudeCodeAdapter()
        groups = [
            flow.pack_group(pack, config, ["src"]),
            flow.ai_tool_group(adapter, config.ai_tools[0], config),
        ]
        summary = flow.build(config, Path("/work/acme"), groups)
        listed = [path for group in summary.groups for path in group.paths]
        tool_paths = [spec.path for spec in adapter.files(config, AiToolScope.PROJECT)]
        expected = ["src/main.py", "pyproject.toml", *tool_paths]
        assert listed == [*expected, "harness.yaml"]
        assert summary.file_count == len(expected) + 1
        assert summary.clashes == []
        assert summary.is_clashing is False

    def test_skipped_and_warnings_are_copied(self) -> None:
        summary = SummaryFlow().build(
            self._config(), Path("/work/acme"), [], skipped=["docs/"], warnings=["No git repository."]
        )
        assert summary.skipped == ["docs/"]
        assert summary.warnings == ["No git repository."]

    def test_two_packs_claiming_one_path_give_one_clash(self) -> None:
        groups = [self._skeleton("python", ["a.py", "shared.cfg"]), self._skeleton("typescript", ["shared.cfg"])]
        summary = SummaryFlow().build(self._config(), Path("/work/acme"), groups)
        clash = SummaryClash(path="shared.cfg", sources=["python", "typescript"], steps=[SummaryStep.LANGUAGES])
        assert summary.clashes == [clash]
        assert summary.is_clashing is True

    def test_a_pack_and_an_ai_tool_claiming_one_path_name_both_steps(self) -> None:
        tool_group = self._group(SummaryGroupKind.AI_TOOL, "codex", SummaryStep.AI_TOOLS, ["AGENTS.md"])
        groups = [self._skeleton("python", ["AGENTS.md"]), tool_group]
        summary = SummaryFlow().build(self._config(), Path("/work/acme"), groups)
        clash = SummaryClash(
            path="AGENTS.md",
            sources=["python", "codex"],
            steps=[SummaryStep.LANGUAGES, SummaryStep.AI_TOOLS],
        )
        assert summary.clashes == [clash]

    def test_a_group_claiming_harness_yaml_clashes_with_the_harness_group(self) -> None:
        groups = [self._skeleton("python", ["harness.yaml"])]
        summary = SummaryFlow().build(self._config(), Path("/work/acme"), groups)
        assert len(summary.clashes) == 1
        assert summary.clashes[0].path == "harness.yaml"
        assert summary.clashes[0].sources == ["python", "harness"]

    def test_clashes_follow_the_order_of_first_claim(self) -> None:
        groups = [self._skeleton("python", ["b", "a"]), self._skeleton("go", ["a", "b"])]
        summary = SummaryFlow().build(self._config(), Path("/work/acme"), groups)
        assert [clash.path for clash in summary.clashes] == ["b", "a"]

    def test_build_creates_nothing_in_the_folder(self, tmp_path: Path) -> None:
        before = sorted(tmp_path.rglob("*"))
        SummaryFlow().build(self._config(), tmp_path, [self._skeleton("python", ["a.py"])])
        assert sorted(tmp_path.rglob("*")) == before == []

    @pytest.mark.parametrize("tool", [AiToolId.CLAUDE_CODE, AiToolId.CODEX, AiToolId.GEMINI, AiToolId.CURSOR])
    def test_an_ai_tool_group_has_the_files_of_its_adapter(self, tool: AiToolId) -> None:
        adapters: Dict[AiToolId, AiToolAdapter] = {
            AiToolId.CLAUDE_CODE: ClaudeCodeAdapter(),
            AiToolId.CODEX: CodexAdapter(),
            AiToolId.GEMINI: GeminiAdapter(),
            AiToolId.CURSOR: CursorAdapter(),
        }
        config = self._config(tools=[tool.value])
        tool_config = AiToolConfig(id=tool, scope=AiToolScope.PROJECT)
        group = SummaryFlow().ai_tool_group(adapters[tool], tool_config, config)
        assert group.source == tool.value
        assert group.paths == [spec.path for spec in adapters[tool].files(config, AiToolScope.PROJECT)]

    def test_two_packs_and_four_adapters_build_in_under_two_seconds(self, tmp_path: Path) -> None:
        tools = ["claude-code", "codex", "gemini", "cursor"]
        config = self._config(tools=tools)
        adapters: List[AiToolAdapter] = [ClaudeCodeAdapter(), CodexAdapter(), GeminiAdapter(), CursorAdapter()]
        packs = [StandInPack("python", ["uv"], ["a.py"]), StandInPack("typescript", ["pnpm", "npm"], ["b.ts"])]
        flow = SummaryFlow()
        started = time.perf_counter()
        groups = [flow.pack_group(pack, config, ["src"]) for pack in packs]
        groups += [
            flow.ai_tool_group(adapter, tool, config) for adapter, tool in zip(adapters, config.ai_tools, strict=True)
        ]
        summary = flow.build(config, tmp_path, groups)
        assert time.perf_counter() - started < 2.0
        assert len(summary.groups) == 7
