from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Set, Tuple

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender
from hscaffold.module.setup.generation.step.file.file import StepFiles


class TestScopeRenderPipeline:
    def _config(self, host: str = "github") -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": ["python"],
                "git": {"host": host},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _pipeline(self, root: Path, host: str = "github") -> List[Tuple[ManagedFile, bytes]]:
        return StepFiles("1.2.3").render_pipeline(self._config(host), root)

    def _paths(self, host: str, root: Path) -> Set[str]:
        return {managed.path for managed, _ in self._pipeline(root, host)}

    def _project_with_pipeline(self, tmp_path: Path, host: str = "github") -> Path:
        root = tmp_path / "project"
        root.mkdir()
        StepFiles("1.2.3").write(root, AiToolScope.PROJECT, self._pipeline(root, host))
        return root

    def _project_with_issue_forms(self, tmp_path: Path, host: str = "github") -> Path:
        root = tmp_path / "project"
        root.mkdir()
        forms = StepFiles("1.2.3").render_issue_forms(self._config(host), root)
        StepFiles("1.2.3").write(root, AiToolScope.PROJECT, self._pipeline(root, host) + forms)
        return root

    def _project_without_pipeline(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        root.mkdir()
        skeleton = ManagedFile(
            path="src/main.py", tool="python", kind=ManagedFileKind.SKELETON, template="main", override=None
        )
        StepFiles("1.2.3").write(root, AiToolScope.PROJECT, [(skeleton, b"print()\n")])
        return root

    def _raw(self, root: Path, host: str = "github", scope: AiToolScope = AiToolScope.PROJECT) -> Dict[str, str]:
        files = ScopeRender(root, scope).render_raw(self._config(host))
        return {file.path: file.text for file in files}

    def _bare(self, tmp_path: Path) -> Path:
        root = tmp_path / "bare"
        root.mkdir()
        return root

    def test_a_manifest_that_lists_a_pipeline_renders_it_again_with_the_same_bytes(self, tmp_path: Path) -> None:
        root = self._project_with_pipeline(tmp_path)
        written = {managed.path: content for managed, content in self._pipeline(root)}
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(self._config())
        rendered = {managed.path: (managed, content) for managed, content in files}
        assert written
        for path, content in written.items():
            assert rendered[path][1] == content
            assert rendered[path][0].kind == ManagedFileKind.CI

    def test_the_raw_texts_hold_the_pipeline_when_the_manifest_lists_it(self, tmp_path: Path) -> None:
        root = self._project_with_pipeline(tmp_path)
        assert self._paths("github", root) <= set(self._raw(root))

    def test_a_manifest_that_lists_no_pipeline_renders_none(self, tmp_path: Path) -> None:
        root = self._project_without_pipeline(tmp_path)
        assert not self._paths("github", root) & set(self._raw(root))
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(self._config())
        assert not self._paths("github", root) & {managed.path for managed, _ in files}

    def test_a_manifest_that_lists_issue_forms_renders_them_again(self, tmp_path: Path) -> None:
        root = self._project_with_issue_forms(tmp_path)
        issue_forms = StepFiles("1.2.3").render_issue_forms(self._config(), root)
        forms = {managed.path: content for managed, content in issue_forms}
        assert forms
        raw = self._raw(root)
        assert set(forms) <= set(raw)
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(self._config())
        rendered = {managed.path: content for managed, content in files}
        for path, content in forms.items():
            assert rendered[path] == content

    def test_a_project_without_a_manifest_renders_none(self, tmp_path: Path) -> None:
        root = self._bare(tmp_path)
        assert not self._paths("github", root) & set(self._raw(root))
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(self._config())
        assert not self._paths("github", root) & {managed.path for managed, _ in files}

    def test_a_project_moved_to_gitlab_renders_only_the_gitlab_file(self, tmp_path: Path) -> None:
        root = self._project_with_pipeline(tmp_path, "github")
        github = self._paths("github", root)
        gitlab = self._paths("gitlab", root)
        assert gitlab
        assert not github & gitlab
        raw = set(self._raw(root, "gitlab"))
        assert gitlab <= raw
        assert not github & raw

    def test_a_project_moved_to_plain_renders_none(self, tmp_path: Path) -> None:
        root = self._project_with_pipeline(tmp_path, "github")
        raw = set(self._raw(root, "plain"))
        assert not self._paths("github", root) & raw
        assert not self._paths("gitlab", root) & raw

    def test_the_global_scope_never_renders_a_pipeline(self, tmp_path: Path) -> None:
        root = self._project_with_pipeline(tmp_path)
        raw = set(self._raw(root, scope=AiToolScope.GLOBAL))
        assert not self._paths("github", root) & raw

    def test_an_override_of_the_pipeline_is_merged(self, tmp_path: Path) -> None:
        root = self._project_with_pipeline(tmp_path)
        path = sorted(self._paths("github", root))[0]
        override = root / ".hscaffold" / "overrides" / path
        override.parent.mkdir(parents=True)
        override.write_bytes(b"mine\n")
        files, report = ScopeRender(root, AiToolScope.PROJECT).render(self._config())
        merged = {managed.path: (managed, content) for managed, content in files}
        assert merged[path][1] == b"mine\n"
        assert merged[path][0].override == f".hscaffold/overrides/{path}"
        assert path in report.applied
