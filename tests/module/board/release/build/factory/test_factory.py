from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.board.release.build.build import ArtefactBuild
from hscaffold.module.board.release.build.factory.factory import ArtefactBuildFactory
from tests.module.board.release.build.stand_in_pack import StandInPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestArtefactBuildFactory:
    def _factory(
        self, home: Path, pack: StandInPack, names: Optional[List[str]] = None, run_steps: bool = True
    ) -> ArtefactBuildFactory:
        root = home / "project"
        (root / "docs").mkdir(parents=True)
        (root / "docs" / "guide.txt").write_text("guide", encoding="utf-8")
        (root / "core").mkdir()
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "release": {
                    "artefacts": [
                        {"name": "core", "kind": "package", "pack": "fake", "folder": "core"},
                        {"name": "docs", "kind": "archive", "paths": ["docs"]},
                    ]
                },
            }
        )
        return ArtefactBuildFactory(
            root,
            config,
            "1.2.0",
            home / "out",
            names=names,
            run_steps=run_steps,
            packs=StandInPackSet([pack]),
        )

    def test_create_returns_a_new_build_each_time(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path, StandInPack(tmp_path / "steps.log"))

        first = factory.create()
        second = factory.create()

        assert isinstance(first, ArtefactBuild)
        assert isinstance(second, ArtefactBuild)
        assert first is not second

    def test_the_created_build_takes_the_parameters_of_the_factory(self, tmp_path: Path) -> None:
        pack = StandInPack(tmp_path / "steps.log")
        build = self._factory(tmp_path, pack, names=["core"]).create()

        asyncio.run(build.execute())

        assert [record.file.rsplit("/", 1)[-1] for record in build.records] == ["core-1.2.0-py3-none-any.whl"]
        assert build.checksum_file == tmp_path / "out" / "sha256sums.txt"
        assert pack.steps_run() == ["version core", "build core"]

    def test_the_created_build_runs_no_step_when_the_factory_says_so(self, tmp_path: Path) -> None:
        pack = StandInPack(tmp_path / "steps.log")
        build = self._factory(tmp_path, pack, names=["docs"], run_steps=False).create()

        asyncio.run(build.execute())

        assert pack.steps_run() == []
        assert [record.name for record in build.records] == ["docs", "docs"]
