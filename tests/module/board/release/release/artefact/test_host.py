from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path
from typing import Callable, Dict, List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.definition.listing.helpers import git
from tests.module.board.release.release.artefact.asset_host import AssetHost
from tests.module.board.release.release.artefact.stand_in_pack import StandInPack
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleaseHostArtefacts:
    def _job(
        self,
        root: Path,
        pack: StandInPack,
        host: AssetHost,
        probe_of: Callable[..., TtyProbe],
        artefact: str = "",
    ) -> int:
        environment: Dict[str, str] = {
            AssetHost.CI_FLAG: "true",
            "PYPI_TOKEN": "a-token",
            "HSCAFFOLD_RELEASE_ARTEFACT": artefact,
        }
        flow = ReleaseFlow(
            root,
            version="1.0.0",
            local=True,
            host=host,
            packs=StandInPackSet([pack]),
            console=TerminalConsole(probe=probe_of(interactive=False, extra=environment)),
        )
        return asyncio.run(flow.release())

    def _built(self, root: Path) -> List[Path]:
        folder = root / "artefacts"
        return sorted(path for path in folder.rglob("*") if path.is_file() and path.name != "sha256sums.txt")

    def test_before_the_tag_the_built_files_are_gathered_and_listed_with_their_checksums(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        pack.prebuild(root, "1.0.0")
        host = AssetHost()

        code = self._job(root, pack, host, probe_of)

        assert code == ExitCode.SUCCESS
        files = self._built(root)
        names = [path.name for path in files]
        assert "pypi-1.0.0-py3-none-any.whl" in names
        assert "cli-1.0.0-py3-none-any.whl" in names
        assert len(files) == 4
        folder = root / "docs" / "releases" / "v1.0.0"
        listed = (folder / "ARTEFACTS.md").read_text(encoding="utf-8")
        note = (folder / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        for path in files:
            checksum = hashlib.sha256(path.read_bytes()).hexdigest()
            for text in (listed, note):
                assert path.name in text
                assert checksum in text
        for ticket in ("T1.01", "T1.02"):
            assert ticket in note
        assert pack.builds() == []
        assert pack.publications() == []
        assert host.uploads == []

    def test_after_the_tag_the_files_are_attached_to_the_release_of_the_host(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        pack.prebuild(root, "1.0.0")
        git(root, "tag", "v1.0.0")
        host = AssetHost()

        code = self._job(root, pack, host, probe_of)

        assert code == ExitCode.SUCCESS
        assert list(host.attached) == ["v1.0.0"]
        assert sorted(path.name for path in host.attached["v1.0.0"]) == sorted(path.name for path in self._built(root))
        assert len(host.uploads) == 4
        assert pack.builds() == []
        assert pack.publications() == []
        assert not pack.index.exists()

    def test_the_artefact_named_by_the_variable_is_published_and_no_other(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        pack.prebuild(root, "1.0.0")
        git(root, "tag", "v1.0.0")

        code = self._job(root, pack, AssetHost(), probe_of, artefact="pypi")

        assert code == ExitCode.SUCCESS
        assert pack.publications() == ["pypi"]
        assert [path.name for path in pack.index.iterdir()] == ["pypi-1.0.0-py3-none-any.whl"]

    def test_an_artefact_with_no_publish_to_is_attached_and_sent_nowhere_else(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        pack.prebuild(root, "1.0.0")
        git(root, "tag", "v1.0.0")
        host = AssetHost()
        self._job(root, pack, host, probe_of)

        code = self._job(root, pack, host, probe_of, artefact="sources")

        assert code == ExitCode.SUCCESS
        assert any(path.name.startswith("sources") for path in host.attached["v1.0.0"])
        assert pack.publications() == []
        assert not pack.index.exists()
