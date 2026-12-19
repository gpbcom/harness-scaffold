from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.setup.generation.step.file.file import StepFiles
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestStepPipeline:
    def _config(self, host: str) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "generated-project"},
                "languages": ["python"],
                "git": {"host": host},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _files(self) -> StepFiles:
        step = CiStep(name="check", arguments=["make", "test"])
        return StepFiles("0.1.0", AdapterLookup(), packs=StandInPackSet([StepPack("alpha", [step])]))

    def _root(self, tmp_path: Path) -> Path:
        root = tmp_path / "scope"
        root.mkdir()
        return root

    def _tree(self, root: Path) -> Dict[str, bytes]:
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}

    @pytest.mark.parametrize(
        ("host", "path"),
        [
            ("github", ".github/workflows/ci.yml"),
            ("gitlab", ".gitlab-ci.yml"),
            ("bitbucket", "bitbucket-pipelines.yml"),
        ],
    )
    def test_the_managed_file_has_the_host_as_tool_the_kind_ci_and_the_template_id(
        self, host: str, path: str, tmp_path: Path
    ) -> None:
        files = self._files().render_pipeline(self._config(host), self._root(tmp_path))
        assert len(files) == 1
        managed, data = files[0]
        assert managed.path == path
        assert managed.tool == host
        assert managed.kind == ManagedFileKind.CI
        assert managed.template == "pipeline/ci.yml"
        assert managed.override is None
        assert b"make test" in data

    def test_an_override_in_the_overrides_folder_is_merged_and_named(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        override = root / OverrideFolder.DEFAULT_FOLDER / ".github/workflows/ci.yml"
        override.parent.mkdir(parents=True)
        override.write_bytes(b"name: mine\n")
        managed, data = self._files().render_pipeline(self._config("github"), root)[0]
        assert data == b"name: mine\n"
        assert managed.override == f"{OverrideFolder.DEFAULT_FOLDER}/.github/workflows/ci.yml"

    def test_plain_gives_an_empty_list(self, tmp_path: Path) -> None:
        assert self._files().render_pipeline(self._config("plain"), self._root(tmp_path)) == []

    def test_nothing_is_written_under_the_scope_root(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        before = self._tree(tmp_path)
        self._files().render_pipeline(self._config("github"), root)
        self._files().render_pipeline(self._config("plain"), root)
        assert self._tree(tmp_path) == before
        assert list(root.iterdir()) == []
