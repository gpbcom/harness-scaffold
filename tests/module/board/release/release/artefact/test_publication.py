from __future__ import annotations

import asyncio
import shutil
import subprocess
from pathlib import Path
from typing import Callable, Dict

import pytest
import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.board.release.artefact.step.step import ArtefactSteps
from hscaffold.module.board.release.exception import SEReleasePublicationFailed, SEReleasePublicationRefused
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.definition.listing.helpers import git
from tests.module.board.release.release.artefact.asset_host import AssetHost
from tests.module.board.release.release.artefact.stand_in_pack import StandInPack
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleasePublication:
    WHEEL: str = "pypi-1.0.0-py3-none-any.whl"

    @pytest.fixture(autouse=True)
    def no_waiting(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(ReleaseFlow, "FOLLOW_INTERVAL_S", 0)

    def _tagged(self, pack: StandInPack) -> Path:
        root = pack.project()
        pack.prebuild(root, "1.0.0")
        git(root, "tag", "v1.0.0")
        return root

    def _new_runner(self, root: Path, pack: StandInPack) -> None:
        """Drop the built files, then run only the version and build steps that the job runs on the tag."""
        for _, folder in pack.PACKAGES:
            shutil.rmtree(root / folder / "dist", ignore_errors=True)
        config = HarnessConfig.model_validate(yaml.safe_load((root / "harness.yaml").read_text(encoding="utf-8")))
        steps = ArtefactSteps()
        for step in [*steps.version_steps(config, "1.0.0", [pack]), *steps.build_steps(config, "1.0.0", [pack])]:
            subprocess.run(step.arguments, cwd=root / step.working_folder, check=True)
        pack.build_log.unlink()

    def _job(
        self,
        root: Path,
        pack: StandInPack,
        host: AssetHost,
        probe: TtyProbe,
    ) -> int:
        flow = ReleaseFlow(
            root,
            version="1.0.0",
            local=True,
            host=host,
            packs=StandInPackSet([pack]),
            console=TerminalConsole(probe=probe),
        )
        return asyncio.run(flow.release())

    def _probe(self, probe_of: Callable[..., TtyProbe], artefact: str = "") -> TtyProbe:
        environment: Dict[str, str] = {
            AssetHost.CI_FLAG: "true",
            "PYPI_TOKEN": "a-token",
            "HSCAFFOLD_RELEASE_ARTEFACT": artefact,
        }
        return probe_of(interactive=False, extra=environment)

    def test_a_failed_publication_run_again_publishes_only_that_artefact_and_attaches_nothing_twice(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        git(root, "tag", "v1.0.0")
        self._new_runner(root, pack)
        host = AssetHost()
        pack.index.mkdir()
        marker = pack.index / ".fail-pypi"
        marker.write_text("", encoding="utf-8")
        self._job(root, pack, host, self._probe(probe_of))
        self._job(root, pack, host, self._probe(probe_of, "cli"))
        with pytest.raises(SEReleasePublicationFailed):
            self._job(root, pack, host, self._probe(probe_of, "pypi"))
        assert pack.publications() == ["cli"]
        marker.unlink()

        self._new_runner(root, pack)
        for artefact in ("", "cli", "pypi"):
            assert self._job(root, pack, host, self._probe(probe_of, artefact)) == ExitCode.SUCCESS

        assert pack.publications() == ["cli", "pypi"]
        assert len(host.uploads) == 4
        assert len(set(host.uploads)) == 4
        assert pack.builds() == []

    def test_the_same_version_with_the_same_checksum_counts_as_published(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = self._tagged(pack)
        pack.index.mkdir()
        shutil.copyfile(root / "dist" / self.WHEEL, pack.index / self.WHEEL)
        probe = self._probe(probe_of, "pypi")

        code = self._job(root, pack, AssetHost(), probe)

        assert code == ExitCode.SUCCESS
        assert pack.publications() == []
        assert "Already published" in words(probe)

    def test_the_same_version_with_another_checksum_is_refused_and_nothing_is_overwritten(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = self._tagged(pack)
        pack.index.mkdir()
        (pack.index / self.WHEEL).write_bytes(b"another build")

        with pytest.raises(SEReleasePublicationRefused):
            self._job(root, pack, AssetHost(), self._probe(probe_of, "pypi"))

        assert pack.publications() == []
        assert (pack.index / self.WHEEL).read_bytes() == b"another build"

    def test_the_person_runs_a_release_left_after_its_tag_again_and_the_workflow_is_started(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        git(root, "tag", "v1.0.0")
        remote = tmp_path / "remote.git"
        git(tmp_path, "init", "-q", "--bare", str(remote))
        git(root, "remote", "add", "origin", str(remote))
        git(root, "push", "-q", "origin", "develop")
        host = AssetHost()
        flow = ReleaseFlow(
            root,
            version="1.0.0",
            host=host,
            packs=StandInPackSet([pack]),
            console=TerminalConsole(probe=probe_of("y\n")),
        )

        code = asyncio.run(flow.release())

        assert code == ExitCode.SUCCESS
        assert host.started == [("ci.yml", "develop", {"version": "1.0.0"})]
        assert pack.publications() == []
        assert host.uploads == []
