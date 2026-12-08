from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.managed.generations.generation import Generation
from hscaffold.managed.manifests.manifest_file import ManifestFile
from hscaffold.models.config.ai_tools.enums import AiToolId, AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.modules.lifecycle.upgrades.upgrade_scope_render import ScopeRender
from hscaffold.modules.setup.interviews.skills.interview_skill_install import InterviewSkillInstall


class TestInterviewSkillInstall:
    VERSION = "0.1.0"
    CLAUDE = ".claude/skills/interview/SKILL.md"
    CODEX = ".agents/skills/interview/SKILL.md"

    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}, {"id": "codex", "scope": "project"}],
            }
        )

    def _roots(self, tmp_path: Path) -> ScopeRoots:
        return ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")

    def _install(self, roots: ScopeRoots) -> InterviewSkillInstall:
        return InterviewSkillInstall(roots, self.VERSION)

    def _snapshot(self, root: Path) -> Dict[str, Tuple[bytes, int]]:
        return {
            path.relative_to(root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in sorted(root.rglob("*"))
            if path.is_file()
        }

    def test_skill_files_keep_only_the_interview_skill_of_every_tool(self, tmp_path: Path) -> None:
        files = self._install(self._roots(tmp_path)).skill_files(self._config(), AiToolScope.PROJECT)
        assert [managed.path for managed, _ in files] == [self.CODEX, self.CLAUDE]
        for managed, data in files:
            assert managed.kind == ManagedFileKind.SKILL
            assert managed.template.endswith("interview")
            assert b"name: interview" in data

    def test_skill_files_keep_only_the_given_tool(self, tmp_path: Path) -> None:
        install = self._install(self._roots(tmp_path))
        files = install.skill_files(self._config(), AiToolScope.PROJECT, AiToolId.CODEX)
        assert [(managed.tool, managed.path) for managed, _ in files] == [("codex", self.CODEX)]

    def test_skill_files_write_nothing(self, tmp_path: Path) -> None:
        roots = self._roots(tmp_path)
        self._install(roots).skill_files(self._config(), AiToolScope.PROJECT)
        assert not roots.project.exists()

    def test_install_writes_the_missing_skill_files_and_lists_them(self, tmp_path: Path) -> None:
        roots = self._roots(tmp_path)
        written = self._install(roots).install(self._config())
        assert written == [self.CODEX, self.CLAUDE]
        manifest = ManifestFile().read(roots.project)
        assert manifest is not None
        assert {entry.path for entry in manifest.files} == {self.CODEX, self.CLAUDE}
        assert (roots.project / self.CLAUDE).is_file()

    def test_install_for_one_tool_writes_only_its_skill(self, tmp_path: Path) -> None:
        roots = self._roots(tmp_path)
        written = self._install(roots).install(self._config(), AiToolId.CODEX)
        assert written == [self.CODEX]
        assert not (roots.project / self.CLAUDE).exists()

    def test_install_keeps_every_other_entry_of_the_manifest(self, tmp_path: Path) -> None:
        roots = self._roots(tmp_path)
        config = self._config()
        everything, _ = ScopeRender(roots.project, AiToolScope.PROJECT).render(config)
        others = [(managed, data) for managed, data in everything if not managed.path.endswith("interview/SKILL.md")]
        Generation(roots.project, AiToolScope.PROJECT, self.VERSION).generate(others)
        before = ManifestFile().read(roots.project)
        assert before is not None
        written = self._install(roots).install(config)
        after = ManifestFile().read(roots.project)
        assert after is not None
        assert written == [self.CODEX, self.CLAUDE]
        assert {entry.path for entry in after.files} == {entry.path for entry in before.files} | set(written)

    def test_a_second_install_returns_nothing_and_changes_nothing(self, tmp_path: Path) -> None:
        roots = self._roots(tmp_path)
        install = self._install(roots)
        install.install(self._config())
        before = self._snapshot(roots.project)
        assert install.install(self._config()) == []
        assert self._snapshot(roots.project) == before

    def test_an_installed_skill_edited_by_hand_is_not_rewritten(self, tmp_path: Path) -> None:
        roots = self._roots(tmp_path)
        install = self._install(roots)
        install.install(self._config())
        target = roots.project / self.CLAUDE
        target.write_bytes(b"mine\n")
        assert install.install(self._config()) == []
        assert target.read_bytes() == b"mine\n"
