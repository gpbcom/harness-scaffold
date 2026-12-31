from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
import yaml
from pydantic import JsonValue
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender
from hscaffold.module.rule.render.render import RuleRender
from hscaffold.module.setup.generation.step.file.file import StepFiles

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}
START = "<!-- hscaffold:rules:start -->"
END = "<!-- hscaffold:rules:end -->"
SKILLS = tuple(SkillPackFile().names())
COMMAND_SKILLS = (
    "tickets-open",
    "tickets-plan",
    "tickets-approve",
    "tickets-run",
    "board-show",
    "board-create",
    "board-publish",
    "board-branches",
    "board-prune",
    "board-release",
    "board-watch",
    "board-babysit",
    "claim-take",
    "claim-handover",
    "claim-release",
    "claim-idle",
)
WRITTEN = ["AGENTS.md", *[f".agents/skills/{name}/SKILL.md" for name in (*SKILLS, *COMMAND_SKILLS)]]


class TestCommonLayerUpgrade:
    def _config(self, tools: List[str]) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": tool, "scope": "project"} for tool in tools],
        }
        return HarnessConfigFile().validate(data)

    def _project(self, tmp_path: Path, tools: List[str], name: str = "project") -> Path:
        folder = tmp_path / name
        folder.mkdir()
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": tool, "scope": "project"} for tool in tools],
        }
        (folder / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        return folder

    def _upgrade(self, project: Path, home: Path, monkeypatch: pytest.MonkeyPatch) -> int:
        home.mkdir(exist_ok=True)
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        result = CliRunner().invoke(HscaffoldCommand().application(), ["upgrade", "--yes"], env=ENVIRONMENT)
        return result.exit_code

    def _block(self, text: str) -> List[str]:
        lines = text.splitlines()
        return lines[lines.index(START) : lines.index(END) + 1]

    def _snapshot(self, folder: Path) -> Dict[str, Tuple[bytes, int]]:
        return {
            str(path.relative_to(folder)): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in sorted(folder.rglob("*"))
            if path.is_file()
        }

    def _scope_files(self, config: HarnessConfig, root: Path) -> Dict[str, Tuple[bytes, str]]:
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(config)
        return {managed.path: (data, managed.tool) for managed, data in files}

    def _init_files(self, config: HarnessConfig, root: Path) -> Dict[str, Tuple[bytes, str]]:
        lookup = AdapterLookup()
        out: Dict[str, Tuple[bytes, str]] = {}
        for adapter in lookup.ai_tools(config, AiToolScope.PROJECT, None):
            for managed, data in StepFiles("0.1.0", lookup).render_harness(config, adapter, AiToolScope.PROJECT, root):
                out[managed.path] = (data, managed.tool)
        return out

    def test_an_upgrade_of_the_common_layer_writes_agents_md_and_every_skill_and_lists_them(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, ["agents-md"])
        assert self._upgrade(project, tmp_path / "home", monkeypatch) == 0
        for path in WRITTEN:
            assert (project / path).is_file(), path
        manifest = json.loads((project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        listed = {entry["path"]: entry["tool"] for entry in manifest["files"]}
        assert listed == {path: "agents-md" for path in WRITTEN}

    def test_a_second_upgrade_changes_nothing(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        project = self._project(tmp_path, ["agents-md"])
        self._upgrade(project, tmp_path / "home", monkeypatch)
        before = self._snapshot(project)
        assert self._upgrade(project, tmp_path / "home", monkeypatch) == 0
        assert self._snapshot(project) == before

    def test_the_rules_block_is_the_one_codex_writes(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        common = self._project(tmp_path, ["agents-md"], "common")
        codex = self._project(tmp_path, ["codex"], "codex")
        self._upgrade(common, tmp_path / "home", monkeypatch)
        self._upgrade(codex, tmp_path / "home", monkeypatch)
        block = self._block((common / "AGENTS.md").read_text(encoding="utf-8"))
        assert block == self._block((codex / "AGENTS.md").read_text(encoding="utf-8"))
        expected = [line for _, line in RuleRender().lines(self._config(["agents-md"]), common)]
        assert block[3 : 3 + len(expected)] == expected

    def test_several_hundred_own_rules_are_cut_to_the_budget_and_named(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, ["agents-md"])
        index = project / ".harness" / "rules" / "index.md"
        index.parent.mkdir(parents=True)
        entries = [
            f'- <a id="own-{n}"></a>[**OWN-{n}**](pages/OWN-{n}.md) **Rule {n}.** Statement of the rule {n}.\n'
            for n in range(1, 401)
        ]
        index.write_text("# Rules\n\n" + "".join(entries), encoding="utf-8")
        assert self._upgrade(project, tmp_path / "home", monkeypatch) == 0
        data = (project / "AGENTS.md").read_bytes()
        assert len(data) <= 12000
        note = re.search(r"(\d+) rules left out: (.+)\.\n", data.decode("utf-8"))
        assert note is not None
        left = note.group(2).split(", ")
        assert int(note.group(1)) == len(left) > 0
        assert "OWN-400" in left
        for key in left:
            assert f"- **{key}**" not in data.decode("utf-8").split("rules left out")[0]

    @pytest.mark.parametrize("tool", ["claude-code", "codex", "gemini", "cursor", "antigravity"])
    @pytest.mark.parametrize("position", ["before", "after"])
    def test_the_files_of_a_tool_are_the_same_once_the_common_layer_is_added(
        self, tmp_path: Path, tool: str, position: str
    ) -> None:
        both = ["agents-md", tool] if position == "before" else [tool, "agents-md"]
        alone_root, with_root = tmp_path / "alone", tmp_path / "with"
        alone_root.mkdir()
        with_root.mkdir()
        alone, together = self._config([tool]), self._config(both)
        for render in (self._scope_files, self._init_files):
            expected = {p: v for p, v in render(alone, alone_root).items() if v[1] == tool}
            found = {p: v for p, v in render(together, with_root).items() if v[1] == tool}
            assert expected
            assert found == expected
