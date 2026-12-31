from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.exception import SETemplateNotFound
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender
from hscaffold.module.rule.render.command.command import CommandRender
from hscaffold.module.rule.render.render import RuleRender
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_lookup import FixedLookup


class TestScopeRender:
    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _greeting(self) -> str:
        commands = CommandRender()
        return commands.place("Hello acme-api\n", commands.block(self._config()))

    def _spec(self, path: str, template: str, kind: FileKind = FileKind.INSTRUCTIONS) -> FileSpec:
        return FileSpec(kind=kind, path=path, template=template, template_version="1.0.0")

    def _render(self, tmp_path: Path, specs: List[FileSpec], rules: Optional[RuleRender] = None) -> ScopeRender:
        templates = tmp_path / "templates"
        templates.mkdir(exist_ok=True)
        (templates / "greeting.tpl").write_text("Hello {{ project.name }}\n", encoding="utf-8")
        (templates / "plain.tpl").write_text("Plain\n", encoding="utf-8")
        root = tmp_path / "scope"
        root.mkdir(exist_ok=True)
        lookup = FixedLookup({"claude-code": EchoAdapter(specs=specs)}, templates)
        return ScopeRender(root, AiToolScope.PROJECT, lookup, rules if rules else RuleRender(layouts=[]))

    def test_each_file_is_rendered_with_its_managed_file_fields(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")])
        files, report = render.render(self._config())
        assert len(files) == 1
        managed, content = files[0]
        assert content == self._greeting().encode("utf-8")
        assert managed.path == "CLAUDE.md"
        assert managed.tool == "claude-code"
        assert managed.kind == ManagedFileKind.INSTRUCTIONS
        assert managed.template == "greeting.tpl"
        assert managed.override is None
        assert report.applied == []

    def test_an_override_is_merged_and_named_in_the_managed_file(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")])
        overrides = tmp_path / "scope" / ".hscaffold" / "overrides"
        overrides.mkdir(parents=True)
        (overrides / "CLAUDE.md").write_bytes(b"mine\n")
        files, report = render.render(self._config())
        managed, content = files[0]
        assert content == b"mine\n"
        assert managed.override == ".hscaffold/overrides/CLAUDE.md"
        assert report.applied == ["CLAUDE.md"]

    def test_the_files_are_sorted_by_path(self, tmp_path: Path) -> None:
        specs = [
            self._spec("zeta.md", "plain.tpl"),
            self._spec("alpha.md", "plain.tpl"),
            self._spec("mid/beta.md", "plain.tpl"),
        ]
        files, _ = self._render(tmp_path, specs).render(self._config())
        assert [managed.path for managed, _ in files] == ["alpha.md", "mid/beta.md", "zeta.md"]

    def test_nothing_is_written_to_the_scope_root(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")])
        render.render(self._config())
        assert list((tmp_path / "scope").rglob("*")) == []

    def test_a_missing_template_is_refused(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "absent.tpl")])
        with pytest.raises(SETemplateNotFound):
            render.render(self._config())

    def test_the_rules_are_rendered_into_the_instruction_file_of_the_tool_as_a_managed_file(
        self, tmp_path: Path
    ) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")], RuleRender())
        files, _ = render.render(self._config())
        by_path = {managed.path: (managed, content) for managed, content in files}
        managed, content = by_path[".claude/rules/index.md"]
        assert managed.kind == ManagedFileKind.RULE
        assert managed.template == RuleRender.TEMPLATE_ID
        assert managed.tool == "claude-code"
        assert content.decode("utf-8").startswith("<!-- hscaffold:rules:start -->")
        assert by_path["CLAUDE.md"][1] == self._greeting().encode("utf-8")

    def test_the_rules_are_rendered_to_the_same_bytes_twice(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")], RuleRender())
        assert render.render(self._config())[0] == render.render(self._config())[0]

    def test_the_raw_render_has_the_same_paths_as_the_render(self, tmp_path: Path) -> None:
        specs = [self._spec("CLAUDE.md", "greeting.tpl"), self._spec("mid/beta.md", "plain.tpl")]
        render = self._render(tmp_path, specs, RuleRender())
        files, _ = render.render(self._config())
        raw = render.render_raw(self._config())
        assert [file.path for file in raw] == [managed.path for managed, _ in files]

    def test_the_raw_render_ignores_an_override_that_the_render_merges(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")])
        overrides = tmp_path / "scope" / ".hscaffold" / "overrides"
        overrides.mkdir(parents=True)
        (overrides / "CLAUDE.md").write_bytes(b"mine\n")
        raw = render.render_raw(self._config())
        assert [(file.path, file.text) for file in raw] == [("CLAUDE.md", self._greeting())]
        assert render.render(self._config())[0][0][1] == b"mine\n"

    def test_each_raw_file_names_the_tool_template_and_kind_it_comes_from(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")], RuleRender())
        raw = render.render_raw(self._config())
        origins = {file.path: (file.tool, file.template, file.kind) for file in raw}
        assert origins["CLAUDE.md"] == ("claude-code", "greeting.tpl", ManagedFileKind.INSTRUCTIONS)
        assert origins[".claude/rules/index.md"] == ("claude-code", RuleRender.TEMPLATE_ID, ManagedFileKind.RULE)
