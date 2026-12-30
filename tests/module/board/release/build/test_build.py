from __future__ import annotations

import asyncio
import hashlib
import os
import shlex
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.module.board.release.artefact.record.enums import ArtefactState
from hscaffold.module.board.release.artefact.exception import (
    SEArtefactFileMissingError,
    SEArtefactVersionMismatchError,
)
from hscaffold.module.board.release.build.build import ArtefactBuild
from hscaffold.module.board.release.exception import SEReleaseBuildFailed
from tests.module.board.release.build.stand_in_pack import StandInPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestArtefactBuild:
    VERSION = "1.2.0"
    INDEX = "https://index.example.com/simple"
    CORE: Dict[str, JsonValue] = {
        "name": "core",
        "kind": "package",
        "pack": "fake",
        "folder": "packages/core",
        "publish-to": INDEX,
    }
    EXTRA: Dict[str, JsonValue] = {"name": "extra", "kind": "package", "pack": "fake", "folder": "packages/extra"}
    TOOL: Dict[str, JsonValue] = {
        "name": "tool",
        "kind": "binary",
        "folder": "tools",
        "command": shlex.join([sys.executable, "build.py"]),
        "outputs": ["bin/tool"],
    }
    DOCS: Dict[str, JsonValue] = {"name": "docs", "kind": "archive", "paths": ["docs"]}
    TOOL_SCRIPT = (
        "import pathlib\n"
        "pathlib.Path('bin').mkdir(exist_ok=True)\n"
        "pathlib.Path('bin/tool').write_text('tool', encoding='utf-8')\n"
    )
    IMAGE: Dict[str, JsonValue] = {"name": "app", "kind": "image", "image": "acme/app", "folder": "."}
    DOCKER_SCRIPT = (
        "import pathlib, sys\n"
        "assert sys.argv[1:4] == ['image', 'save', '--output']\n"
        "pathlib.Path(sys.argv[4]).write_text(sys.argv[5], encoding='utf-8')\n"
    )
    GATHERED = ["core-1.2.0-py3-none-any.whl", "docs-1.2.0.tar.gz", "docs-1.2.0.zip", "tool-1.2.0"]

    def _project(self, home: Path) -> Path:
        root = home / "project"
        for folder in ("packages/core", "packages/extra", "tools", "docs"):
            (root / folder).mkdir(parents=True)
        (root / "tools" / "build.py").write_text(self.TOOL_SCRIPT, encoding="utf-8")
        (root / "docs" / "guide.txt").write_text("guide", encoding="utf-8")
        return root

    def _config(self, artefacts: Optional[List[Dict[str, JsonValue]]]) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if artefacts is not None:
            data["release"] = {"artefacts": [*artefacts]}
        return HarnessConfig.model_validate(data)

    def _build(
        self,
        home: Path,
        pack: StandInPack,
        artefacts: Optional[List[Dict[str, JsonValue]]],
        names: Optional[Sequence[str]] = None,
        run_steps: bool = True,
        out_name: str = "artefacts",
    ) -> ArtefactBuild:
        return ArtefactBuild(
            home / "project",
            self._config(artefacts),
            self.VERSION,
            home / out_name,
            names=names,
            run_steps=run_steps,
            packs=StandInPackSet([pack]),
        )

    def _prebuild(self, root: Path) -> None:
        dist = root / "packages" / "core" / "dist"
        dist.mkdir()
        with zipfile.ZipFile(dist / "core-1.2.0-py3-none-any.whl", "w") as wheel:
            wheel.writestr("core-1.2.0.dist-info/METADATA", "Name: core\nVersion: 1.2.0\n")
        (root / "tools" / "bin").mkdir()
        (root / "tools" / "bin" / "tool").write_text("tool", encoding="utf-8")

    def _docker(self, home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Put a stand-in ``docker`` that saves the name of the image on the path."""
        program = home / "bin" / "docker"
        program.parent.mkdir()
        program.write_text(f"#!{sys.executable}\n{self.DOCKER_SCRIPT}", encoding="utf-8")
        program.chmod(0o755)
        monkeypatch.setenv("PATH", f"{program.parent}{os.pathsep}{os.environ['PATH']}")

    def test_without_steps_a_built_image_is_saved_and_recorded_with_its_checksum(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._project(tmp_path)
        self._docker(tmp_path, monkeypatch)
        build = self._build(tmp_path, StandInPack(tmp_path / "steps.log"), [self.IMAGE], run_steps=False)

        asyncio.run(build.execute())

        [record] = build.records
        assert (record.kind, record.file) == (ArtefactKind.IMAGE, "app-1.2.0.tar")
        assert record.sha256 == hashlib.sha256(b"acme/app:1.2.0").hexdigest()
        assert build.checksum_file is not None
        assert build.checksum_file.read_text(encoding="utf-8") == f"{record.sha256}  {record.file}\n"

    def test_each_file_is_recorded_as_built_with_its_checksum_sorted_by_file(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        pack = StandInPack(tmp_path / "steps.log")
        build = self._build(tmp_path, pack, [self.TOOL, self.DOCS, self.CORE])

        asyncio.run(build.execute())

        out_dir = tmp_path / "artefacts"
        files = [record.file for record in build.records]
        assert files == sorted(files)
        assert sorted(Path(file).name for file in files) == self.GATHERED
        for record in build.records:
            assert record.sha256 == hashlib.sha256((out_dir / record.file).read_bytes()).hexdigest()
            assert record.state is ArtefactState.BUILT
        assert build.failed_step is None

    def test_each_record_takes_its_kind_and_target_from_its_artefact(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        build = self._build(tmp_path, StandInPack(tmp_path / "steps.log"), [self.CORE, self.DOCS])

        asyncio.run(build.execute())

        found = {(record.name, record.kind, record.publish_to) for record in build.records}
        assert found == {("core", ArtefactKind.PACKAGE, self.INDEX), ("docs", ArtefactKind.ARCHIVE, None)}

    def test_the_checksum_file_lists_every_record(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        build = self._build(tmp_path, StandInPack(tmp_path / "steps.log"), [self.CORE, self.TOOL, self.DOCS])

        asyncio.run(build.execute())

        assert build.checksum_file == tmp_path / "artefacts" / "sha256sums.txt"
        expected = "".join(f"{record.sha256}  {record.file}\n" for record in build.records)
        assert build.checksum_file.read_text(encoding="utf-8") == expected

    def test_the_version_is_written_before_any_artefact_is_built(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        pack = StandInPack(tmp_path / "steps.log")

        asyncio.run(self._build(tmp_path, pack, [self.CORE, self.EXTRA]).execute())

        assert pack.steps_run() == ["version core", "version extra", "build core", "build extra"]

    @pytest.mark.parametrize(
        ("artefacts", "names"),
        [([CORE, DOCS], []), (None, None), ([], None)],
        ids=["no-name-selected", "no-release-section", "no-artefact"],
    )
    def test_nothing_runs_when_no_artefact_is_selected(
        self, tmp_path: Path, artefacts: Optional[List[Dict[str, JsonValue]]], names: Optional[List[str]]
    ) -> None:
        self._project(tmp_path)
        pack = StandInPack(tmp_path / "steps.log")
        build = self._build(tmp_path, pack, artefacts, names=names)

        asyncio.run(build.execute())

        assert build.records == []
        assert build.checksum_file is None
        assert build.failed_step is None
        assert pack.steps_run() == []
        assert not (tmp_path / "artefacts").exists()

    def test_names_selects_the_artefacts_that_are_built(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        pack = StandInPack(tmp_path / "steps.log")
        build = self._build(tmp_path, pack, [self.CORE, self.EXTRA, self.DOCS], names=["core"])

        asyncio.run(build.execute())

        assert [record.name for record in build.records] == ["core"]
        assert pack.steps_run() == ["version core", "build core"]

    def test_a_failing_build_step_stops_the_release_and_runs_no_later_step(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        pack = StandInPack(tmp_path / "steps.log", failing=["core"])
        build = self._build(tmp_path, pack, [self.CORE, self.EXTRA, self.DOCS])

        with pytest.raises(SEReleaseBuildFailed, match="build-core"):
            asyncio.run(build.execute())

        assert build.failed_step == "build-core"
        assert pack.steps_run() == ["version core", "version extra", "build core"]
        assert build.records == []
        assert build.checksum_file is None

    @pytest.mark.parametrize("wrong", ["named_version", "metadata_version"])
    def test_a_wheel_at_another_version_is_refused(self, tmp_path: Path, wrong: str) -> None:
        self._project(tmp_path)
        pack = StandInPack(tmp_path / "steps.log", **{wrong: "9.9.9"})
        build = self._build(tmp_path, pack, [self.CORE])

        with pytest.raises(SEArtefactVersionMismatchError, match=r"9\.9\.9"):
            asyncio.run(build.execute())

        assert build.checksum_file is None

    def test_without_steps_only_the_files_already_built_are_gathered(self, tmp_path: Path) -> None:
        self._prebuild(self._project(tmp_path))
        pack = StandInPack(tmp_path / "steps.log")
        build = self._build(tmp_path, pack, [self.CORE, self.TOOL, self.DOCS], run_steps=False)

        asyncio.run(build.execute())

        assert pack.steps_run() == []
        assert sorted(Path(record.file).name for record in build.records) == self.GATHERED

    def test_without_steps_a_file_that_was_not_built_is_refused(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        build = self._build(tmp_path, StandInPack(tmp_path / "steps.log"), [self.CORE], run_steps=False)

        with pytest.raises(SEArtefactFileMissingError):
            asyncio.run(build.execute())

    def test_two_runs_on_one_tree_give_the_same_names(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        pack = StandInPack(tmp_path / "steps.log")
        artefacts = [self.CORE, self.TOOL, self.DOCS]
        first = self._build(tmp_path, pack, artefacts, out_name="first")
        second = self._build(tmp_path, pack, artefacts, out_name="second")

        asyncio.run(first.execute())
        asyncio.run(second.execute())

        assert [record.file for record in first.records] == [record.file for record in second.records]

    def test_close_is_safe_without_initialize(self, tmp_path: Path) -> None:
        build = self._build(tmp_path, StandInPack(tmp_path / "steps.log"), [self.CORE])

        asyncio.run(build.close())

        assert build.records == []

    def test_close_is_safe_after_a_failed_initialize(self, tmp_path: Path) -> None:
        (tmp_path / "taken").write_text("a file", encoding="utf-8")
        build = self._build(tmp_path, StandInPack(tmp_path / "steps.log"), [self.CORE], out_name="taken/out")

        with pytest.raises(NotADirectoryError):
            asyncio.run(build.initialize())
        asyncio.run(build.close())

        assert build.records == []
