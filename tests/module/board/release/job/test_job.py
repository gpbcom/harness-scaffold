from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Type

import pytest
from pydantic import JsonValue

from hscaffold.core.exception import SEError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.theme.theme import Theme
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.release.artefact.record.enums import ArtefactState
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.exception import (
    SEReleasePublicationFailed,
    SEReleasePublicationRefused,
    SEReleaseSecretMissing,
)
from hscaffold.module.board.release.job.job import ReleaseHostJob
from tests.module.board.release.job.asset_host import AssetHost
from tests.module.board.release.job.stand_in_pack import StandInPack
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleaseHostJob:
    VERSION = "1.2.0"
    TAG = "v1.2.0"
    NOTES = "The notes of the release."
    SECRET = "sentinel-value-7f3a9c"
    ARTEFACTS = ("cli", "core")

    def _config(self, pack: StandInPack, release: bool = True, folder: Optional[str] = None) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if release:
            section: Dict[str, JsonValue] = {
                "artefacts": [
                    {
                        "name": name,
                        "kind": "package",
                        "pack": "python",
                        "folder": name,
                        "publish-to": str(pack.index),
                        "credential-key": "pypi-token",
                    }
                    for name in self.ARTEFACTS
                ]
            }
            if folder:
                section["artefacts-dir"] = folder
            data["release"] = section
        return HarnessConfig.model_validate(data)

    def _project(self, tmp_path: Path) -> Path:
        """A project whose packages the steps of the release workflow have already built."""
        root = tmp_path / "project"
        for name in self.ARTEFACTS:
            built = root / name / "dist" / f"{name}-{self.VERSION}.pkg"
            built.parent.mkdir(parents=True)
            built.write_bytes(f"content of {name}".encode())
        (tmp_path / "index").mkdir()
        return root

    def _job(
        self,
        root: Path,
        pack: StandInPack,
        probe: Optional[TtyProbe] = None,
        host: Optional[AssetHost] = None,
        environment: Optional[Dict[str, str]] = None,
        config: Optional[HarnessConfig] = None,
    ) -> ReleaseHostJob:
        return ReleaseHostJob(
            root,
            config or self._config(pack),
            host or AssetHost(),
            TerminalConsole(probe=probe or TtyProbe(interactive=False)),
            {"PYPI_TOKEN": self.SECRET} if environment is None else environment,
            packs=StandInPackSet([pack]),
        )

    def _printed(self, probe: TtyProbe) -> str:
        return " ".join(probe.output.getvalue().split())

    def _warning(self, reason: str, instead: str) -> str:
        return f"{Theme().badge(LineKind.WARNING, True)} {reason} {instead}"

    @pytest.mark.parametrize(
        ("release", "folder", "expected"),
        [
            (True, "built/<version>/files", "built/1.2.0/files"),
            (True, "out", "out"),
            (True, None, "artefacts"),
            (False, None, "artefacts"),
        ],
    )
    def test_the_artefacts_folder_is_the_one_of_the_version(
        self, tmp_path: Path, release: bool, folder: Optional[str], expected: str
    ) -> None:
        pack = StandInPack(tmp_path)
        job = self._job(tmp_path, pack, config=self._config(pack, release, folder))

        assert job.out_dir(self.VERSION) == tmp_path / expected

    @pytest.mark.parametrize(
        ("environment", "expected"),
        [
            ({}, None),
            ({"HSCAFFOLD_RELEASE_ARTEFACT": ""}, None),
            ({"HSCAFFOLD_RELEASE_ARTEFACT": "  "}, None),
            ({"HSCAFFOLD_RELEASE_ARTEFACT": " core "}, "core"),
        ],
    )
    def test_the_artefact_to_publish_is_read_from_the_variable(
        self, tmp_path: Path, environment: Dict[str, str], expected: Optional[str]
    ) -> None:
        job = self._job(tmp_path, StandInPack(tmp_path), environment=environment)

        assert job.artefact() == expected

    def test_the_built_files_are_gathered_and_no_build_step_runs(self, tmp_path: Path) -> None:
        pack = StandInPack(tmp_path)
        job = self._job(self._project(tmp_path), pack)

        records = asyncio.run(job.gather(self.VERSION, None))

        assert sorted(record.name for record in records) == list(self.ARTEFACTS)
        for record in records:
            content = (job.out_dir(self.VERSION) / record.file).read_bytes()
            assert content == f"content of {record.name}".encode()
            assert record.sha256 == hashlib.sha256(content).hexdigest()
            assert record.state is ArtefactState.BUILT
        assert not pack.step_log.exists()

    @pytest.mark.parametrize(("names", "expected"), [(["core"], ["core"]), ([], [])])
    def test_only_the_named_artefacts_are_gathered(self, tmp_path: Path, names: List[str], expected: List[str]) -> None:
        job = self._job(self._project(tmp_path), StandInPack(tmp_path))

        records = asyncio.run(job.gather(self.VERSION, names))

        assert [record.name for record in records] == expected

    def test_a_project_without_artefacts_gathers_nothing(self, tmp_path: Path) -> None:
        pack = StandInPack(tmp_path)
        job = self._job(tmp_path, pack, config=self._config(pack, release=False))

        assert asyncio.run(job.gather(self.VERSION, None)) == []

    def test_the_release_is_created_once_with_every_file_attached(self, tmp_path: Path) -> None:
        host = AssetHost()
        probe = TtyProbe(interactive=False)
        job = self._job(self._project(tmp_path), StandInPack(tmp_path), probe=probe, host=host)

        records = asyncio.run(job.attach(self.VERSION, self.NOTES, None))

        out_dir = job.out_dir(self.VERSION)
        assert host.releases == [(self.TAG, self.NOTES, [out_dir / record.file for record in records])]
        assert len(host.uploads) == len(self.ARTEFACTS)
        assert [record.state for record in records] == [ArtefactState.ATTACHED] * len(self.ARTEFACTS)
        printed = self._printed(probe)
        for record in records:
            line = ReleaseHostJob.ATTACHED_LINE.format(file=record.file, tag=self.TAG)
            assert printed.count(line) == 1

    def test_a_second_attach_uploads_nothing_new(self, tmp_path: Path) -> None:
        host = AssetHost()
        job = self._job(self._project(tmp_path), StandInPack(tmp_path), host=host)
        asyncio.run(job.attach(self.VERSION, self.NOTES, None))
        uploaded = list(host.uploads)

        records = asyncio.run(job.attach(self.VERSION, self.NOTES, None))

        assert host.uploads == uploaded
        assert [record.state for record in records] == [ArtefactState.ATTACHED] * len(self.ARTEFACTS)

    def test_a_file_the_release_does_not_list_is_marked_failed(self, tmp_path: Path) -> None:
        host = AssetHost(refused=[f"cli-{self.VERSION}.pkg"])
        probe = TtyProbe(interactive=False)
        job = self._job(self._project(tmp_path), StandInPack(tmp_path), probe=probe, host=host)

        records = asyncio.run(job.attach(self.VERSION, self.NOTES, None))

        states = {record.name: record.state for record in records}
        assert states == {"cli": ArtefactState.FAILED, "core": ArtefactState.ATTACHED}
        for record in records:
            line = ReleaseHostJob.ATTACHED_LINE.format(file=record.file, tag=self.TAG)
            assert (line in self._printed(probe)) == (record.name == "core")

    def test_a_degraded_host_marks_the_files_failed_and_prints_its_warnings(self, tmp_path: Path) -> None:
        probe = TtyProbe(interactive=False)
        host = AssetHost(degraded=True)
        job = self._job(self._project(tmp_path), StandInPack(tmp_path), probe=probe, host=host)

        records = asyncio.run(job.attach(self.VERSION, self.NOTES, None))

        assert [record.state for record in records] == [ArtefactState.FAILED] * len(self.ARTEFACTS)
        printed = self._printed(probe)
        assert self._warning(AssetHost.ATTACH_REASON, AssetHost.ATTACH_INSTEAD) in printed
        assert self._warning(AssetHost.LIST_REASON, AssetHost.LIST_INSTEAD) in printed
        assert ReleaseHostJob.ATTACHED_LINE.format(file=records[0].file, tag=self.TAG) not in printed

    def test_the_named_artefact_is_published_into_the_index_folder(self, tmp_path: Path) -> None:
        pack = StandInPack(tmp_path)
        probe = TtyProbe(interactive=False)
        job = self._job(self._project(tmp_path), pack, probe=probe)

        records = asyncio.run(job.publish(self.VERSION, "core", None))

        assert [(record.name, record.state) for record in records] == [("core", ArtefactState.PUBLISHED)]
        assert pack.publications() == ["core"]
        assert [path.name for path in pack.index.iterdir()] == [f"core-{self.VERSION}.pkg"]
        printed = self._printed(probe)
        line = ReleaseHostJob.PUBLISHED_LINE.format(file=records[0].file, target=pack.index)
        assert printed.count(line) == 1
        assert self.SECRET not in printed

    def test_a_second_publication_is_skipped(self, tmp_path: Path) -> None:
        pack = StandInPack(tmp_path)
        root = self._project(tmp_path)
        asyncio.run(self._job(root, pack).publish(self.VERSION, "core", None))
        probe = TtyProbe(interactive=False)

        records: List[ReleaseArtefactRecord] = asyncio.run(
            self._job(root, pack, probe=probe).publish(self.VERSION, "core", None)
        )

        assert pack.publications() == ["core"]
        assert [record.state for record in records] == [ArtefactState.PUBLISHED]
        printed = self._printed(probe)
        assert ReleaseHostJob.SKIPPED_LINE.format(file=records[0].file, target=pack.index) in printed
        assert ReleaseHostJob.PUBLISHED_LINE.format(file=records[0].file, target=pack.index) not in printed

    @pytest.mark.parametrize(
        ("in_index", "content", "secret", "expected"),
        [
            (f"core-{VERSION}.pkg", b"another content", SECRET, SEReleasePublicationRefused),
            (".fail-core", b"", SECRET, SEReleasePublicationFailed),
            (".unused", b"", "", SEReleaseSecretMissing),
        ],
    )
    def test_a_publication_that_cannot_be_made_is_propagated(
        self, tmp_path: Path, in_index: str, content: bytes, secret: str, expected: Type[SEError]
    ) -> None:
        pack = StandInPack(tmp_path)
        job = self._job(self._project(tmp_path), pack, environment={"PYPI_TOKEN": secret})
        (pack.index / in_index).write_bytes(content)

        with pytest.raises(expected):
            asyncio.run(job.publish(self.VERSION, "core", None))

        assert pack.publications() == []
        assert (pack.index / in_index).read_bytes() == content
