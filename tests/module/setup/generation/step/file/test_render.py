from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.exception import SETemplateNotFound, SETemplateVariableMissing
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.module.setup.generation.step.file.file import StepFiles
from tests.module.setup.generation.step.file.fake_pack import FakePack


class TestStepFilesRender:
    def _config(self, name: str = "generated-project", language: str = "python") -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": name},
                "languages": [language],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _root(self, tmp_path: Path) -> Path:
        root = tmp_path / "scope"
        root.mkdir()
        return root

    def _tree(self, root: Path) -> Dict[str, bytes]:
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}

    def test_the_python_skeleton_gives_one_file_per_target_path_sorted_with_the_pack_as_tool(
        self, tmp_path: Path
    ) -> None:
        config = self._config()
        pack = PythonPack()
        files = StepFiles("0.1.0").render_skeleton(config, pack, ["."], self._root(tmp_path))
        expected = sorted(file.target_path for file in pack.skeleton(config, ["."]))
        assert [managed.path for managed, _ in files] == expected
        assert {managed.tool for managed, _ in files} == {"python"}
        content = {managed.path: data for managed, data in files}
        assert b"generated-project" in content["pyproject.toml"]

    def test_a_pack_template_is_rendered_with_the_project_name_and_its_id_is_recorded(self, tmp_path: Path) -> None:
        files = StepFiles("0.1.0").render_skeleton(
            self._config("acme-api"), FakePack(only_readme=True), ["."], self._root(tmp_path)
        )
        assert len(files) == 1
        managed, data = files[0]
        assert managed.path == "README.md"
        assert managed.tool == "fake"
        assert managed.kind == ManagedFileKind.SKELETON
        assert managed.template == "fake-readme.md.tpl"
        assert managed.override is None
        assert data == b"Welcome to acme-api\n"

    def test_a_missing_value_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SETemplateVariableMissing):
            StepFiles("0.1.0").render_skeleton(self._config(), FakePack(), ["."], self._root(tmp_path))

    def test_a_template_file_that_is_absent_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SETemplateNotFound):
            StepFiles("0.1.0").render_skeleton(
                self._config(), FakePack(absent_template=True), ["."], self._root(tmp_path)
            )

    def test_an_override_is_merged_and_named_in_the_managed_file(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        overrides = root / OverrideFolder.DEFAULT_FOLDER
        overrides.mkdir(parents=True)
        (overrides / "README.md").write_bytes(b"mine\n")
        files = StepFiles("0.1.0").render_skeleton(self._config(), FakePack(only_readme=True), ["."], root)
        managed, data = files[0]
        assert data == b"mine\n"
        assert managed.override == f"{OverrideFolder.DEFAULT_FOLDER}/README.md"

    def test_an_extend_header_in_the_comment_of_the_language_extends_the_file(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        override = root / OverrideFolder.DEFAULT_FOLDER / "src/greeting.ts"
        override.parent.mkdir(parents=True)
        override.write_bytes(b"// hscaffold-override: extend\nexport const mine = 1;\n")
        files = StepFiles("0.1.0").render_skeleton(self._config(language="typescript"), TypeScriptPack(), ["."], root)
        data = {managed.path: content for managed, content in files}["src/greeting.ts"]
        assert data.endswith(b"export const mine = 1;\n")
        assert b"hscaffold-override" not in data
        assert data != b"export const mine = 1;\n"

    def test_the_harness_of_claude_code_gives_the_paths_of_the_adapter(self, tmp_path: Path) -> None:
        config = self._config()
        lookup = AdapterLookup()
        adapter = lookup.ai_tools(config, AiToolScope.PROJECT, None)[0]
        files = StepFiles("0.1.0", lookup).render_harness(config, adapter, AiToolScope.PROJECT, self._root(tmp_path))
        expected = sorted(spec.path for spec in adapter.files(config, AiToolScope.PROJECT))
        assert [managed.path for managed, _ in files] == expected
        assert "CLAUDE.md" in expected
        assert {managed.tool for managed, _ in files} == {"claude-code"}

    def test_two_renders_give_the_same_bytes(self, tmp_path: Path) -> None:
        config = self._config()
        root = self._root(tmp_path)
        lookup = AdapterLookup()
        adapter = lookup.ai_tools(config, AiToolScope.PROJECT, None)[0]
        step_files = StepFiles("0.1.0", lookup)
        first = step_files.render_harness(config, adapter, AiToolScope.PROJECT, root)
        assert first == step_files.render_harness(config, adapter, AiToolScope.PROJECT, root)
        assert step_files.render_skeleton(config, PythonPack(), ["."], root) == step_files.render_skeleton(
            config, PythonPack(), ["."], root
        )

    def test_nothing_is_written_under_the_scope_root(self, tmp_path: Path) -> None:
        config = self._config()
        root = self._root(tmp_path)
        lookup = AdapterLookup()
        adapter = lookup.ai_tools(config, AiToolScope.PROJECT, None)[0]
        before = self._tree(tmp_path)
        StepFiles("0.1.0", lookup).render_skeleton(config, PythonPack(), ["."], root)
        StepFiles("0.1.0", lookup).render_harness(config, adapter, AiToolScope.PROJECT, root)
        assert self._tree(tmp_path) == before
        assert list(root.iterdir()) == []
