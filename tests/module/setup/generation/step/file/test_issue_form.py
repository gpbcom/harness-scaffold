from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.module.setup.generation.step.file.file import StepFiles
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet

GITHUB_FORMS = [
    ".github/ISSUE_TEMPLATE/bug-report.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/feature-request.yml",
]


class TestStepFilesIssueForms:
    def _git(self, host: str) -> Dict[str, JsonValue]:
        git: Dict[str, JsonValue] = {"host": host, "repository": "acme/demo"}
        if host == "github":
            git["site"] = "https://github.com"
        return git

    def _config(self, host: str) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "generated-project"},
                "languages": ["python"],
                "git": self._git(host),
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _files(self) -> StepFiles:
        return StepFiles("0.1.0", AdapterLookup(), packs=StandInPackSet([StepPack("alpha", [])]))

    def _root(self, tmp_path: Path) -> Path:
        root = tmp_path / "scope"
        root.mkdir()
        return root

    def _paths(self, root: Path) -> List[str]:
        return [p.relative_to(root).as_posix() for p in sorted(root.rglob("*")) if p.is_file()]

    def test_github_gives_a_managed_file_for_each_form_path(self, tmp_path: Path) -> None:
        files = self._files().render_issue_forms(self._config("github"), self._root(tmp_path))

        assert [managed.path for managed, _ in files] == GITHUB_FORMS
        assert all(managed.tool == "github" for managed, _ in files)
        assert all(managed.kind == ManagedFileKind.CI for managed, _ in files)
        assert all(data for _, data in files)

    def test_the_manifest_lists_each_form_with_its_hash_after_the_write(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        step_files = self._files()
        files = step_files.render_issue_forms(self._config("github"), root)

        step_files.write(root, AiToolScope.PROJECT, files)

        manifest = ManifestFile().read(root)
        assert manifest is not None
        assert {entry.path: entry.hash for entry in manifest.files} == {
            managed.path: TextFile().digest(data) for managed, data in files
        }
        assert sorted(entry.path for entry in manifest.files) == GITHUB_FORMS

    def test_plain_git_gives_an_empty_list_and_writes_nothing(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        step_files = self._files()

        files = step_files.render_issue_forms(self._config("plain"), root)
        step_files.write(root, AiToolScope.PROJECT, files)

        assert files == []
        assert not any(path.startswith(".github") for path in self._paths(root))

    @pytest.mark.parametrize("edit", [b"edited by hand\n", b""])
    def test_a_hand_edited_form_no_longer_matches_the_hash_of_the_manifest(self, edit: bytes, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        step_files = self._files()
        step_files.write(root, AiToolScope.PROJECT, step_files.render_issue_forms(self._config("github"), root))
        form = root / GITHUB_FORMS[0]

        form.write_bytes(edit)

        manifest = ManifestFile().read(root)
        assert manifest is not None
        held = {entry.path: entry.hash for entry in manifest.files}[GITHUB_FORMS[0]]
        assert TextFile().digest(form.read_bytes()) != held
