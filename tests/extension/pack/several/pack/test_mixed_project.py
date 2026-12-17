from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.generation.claim.claim import PackClaim
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.pack.ownership.ownership import PackOwnership
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand


class TestMixedProject:
    FOLDERS: Dict[str, str] = {"python": "backend", "typescript": "frontend"}

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python", "typescript"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _batch(self) -> Tuple[List[Tuple[ManagedFile, bytes]], List[PackOwnership]]:
        config = self._config()
        python = PythonPack()
        typescript = TypeScriptPack()
        sources = (
            ("python", python.skeleton(config, ["backend"]), python.template_path),
            (
                "typescript",
                typescript.skeleton(config, ["frontend"]),
                lambda name: typescript.templates_folder() / name,
            ),
        )
        batch: List[Tuple[ManagedFile, bytes]] = []
        for pack_id, files, locate in sources:
            for file in files:
                renderer = TemplateRenderer([Template(id=file.template, version="1", path=locate(file.template))])
                content = renderer.render(file.template, config).text.encode("utf-8")
                managed = ManagedFile(
                    path=file.target_path, tool=pack_id, kind=ManagedFileKind.SKELETON, template=file.template
                )
                batch.append((managed, content))
        owners = [
            PackOwnership(pack="python", folders=["backend"]),
            PackOwnership(pack="typescript", folders=["frontend"]),
        ]
        return batch, owners

    def _environment(self) -> Dict[str, str]:
        env = dict(os.environ)
        for name in list(env):
            if name in ("VIRTUAL_ENV", "PYTHONPATH", "PYTHONHOME") or name.startswith("PYTEST_"):
                del env[name]
        return env

    def _commands(self, pack_id: str) -> List[ToolchainCommand]:
        pack = PythonPack() if pack_id == "python" else TypeScriptPack()
        return pack.commands("default")

    def test_both_skeletons_are_generated_each_in_its_own_folder(self, tmp_path: Path) -> None:
        batch, owners = self._batch()
        manifest = PackClaim().generate(Generation(tmp_path, AiToolScope.PROJECT, "0.0.0"), owners, batch)
        assert {file.tool for file, _ in batch} == {"python", "typescript"}
        for file, content in batch:
            assert (tmp_path / file.path).read_bytes() == content
            expected = "backend/" if file.tool == "python" else "frontend/"
            assert file.path.startswith(expected), file.path
        paths = [entry.path for entry in manifest.files]
        assert sorted(paths) == sorted(file.path for file, _ in batch)
        assert len(paths) == len(set(paths))
        for file, _ in batch:
            entry = manifest.entry(file.path)
            assert entry is not None
            assert entry.tool == file.tool
            assert entry.kind == ManagedFileKind.SKELETON
        stored = ManifestFile().read(tmp_path)
        assert stored is not None
        assert sorted(entry.path for entry in stored.files) == sorted(paths)

    @pytest.mark.timeout(1800)
    @pytest.mark.parametrize("pack_id", ["python", "typescript"])
    def test_each_pack_passes_its_five_commands_in_its_own_folder(self, tmp_path: Path, pack_id: str) -> None:
        batch, owners = self._batch()
        PackClaim().generate(Generation(tmp_path, AiToolScope.PROJECT, "0.0.0"), owners, batch)
        commands = self._commands(pack_id)
        assert [command.name for command in commands][:5] == ["install", "format", "lint", "typecheck", "test"]
        for command in commands[:5]:
            if shutil.which(command.arguments[0]) is None:
                pytest.skip(f"The program {command.arguments[0]} is not installed.")
        for command in commands[:5]:
            folder = (tmp_path / self.FOLDERS[pack_id] / command.working_folder).resolve()
            result = subprocess.run(
                [str(shutil.which(command.arguments[0])), *command.arguments[1:]],
                cwd=folder,
                env=self._environment(),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=1500,
            )
            assert result.returncode == 0, f"{command.name}: {result.stdout}{result.stderr}"
