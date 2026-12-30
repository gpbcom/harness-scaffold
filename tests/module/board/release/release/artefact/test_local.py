from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from typing import Callable, Dict, List, Optional, Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.release.artefact.exception import SEArtefactVersionMismatchError
from hscaffold.module.board.release.exception import SEReleaseBuildFailed, SEReleaseSuiteFailed
from hscaffold.module.board.release.release import ReleaseFlow
from tests.module.board.release.release.artefact.stand_in_pack import StandInPack
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


class TestReleaseLocalArtefacts:
    NAME: str = "First public release"
    NOTES: str = "docs/releases/v1.0.0/RELEASE_NOTES.md"
    LISTED: str = "docs/releases/v1.0.0/ARTEFACTS.md"

    def _release(self, root: Path, pack: StandInPack, probe: TtyProbe) -> int:
        flow = ReleaseFlow(root, packs=StandInPackSet([pack]), console=TerminalConsole(probe=probe))
        return asyncio.run(flow.release())

    def _definition_line(self, state: str) -> str:
        return " ".join(ReleaseFlow.DEFINITION_LINE.format(version="1.0.0", name=self.NAME, state=state).split())

    def _names(self, root: Path) -> List[str]:
        folder = root / "artefacts"
        return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())

    def test_the_artefacts_are_built_and_the_note_is_written(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        probe = probe_of()

        code = self._release(root, pack, probe)

        assert code == ExitCode.SUCCESS
        names = self._names(root)
        assert any(name.endswith("pypi-1.0.0-py3-none-any.whl") for name in names)
        assert any(name.endswith("cli-1.0.0-py3-none-any.whl") for name in names)
        assert "sha256sums.txt" in names
        note = (root / self.NOTES).read_text(encoding="utf-8")
        assert self.NAME in note
        assert "pypi-1.0.0-py3-none-any.whl" in note
        assert (root / self.LISTED).is_file()
        assert self._definition_line("released") in words(probe)

    def test_the_merge_the_tag_and_every_publication_are_left_to_the_person(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
        state: Callable[[Path], Dict[str, str]],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        before = state(root)
        probe = probe_of()

        self._release(root, pack, probe)

        text = words(probe)
        for step in ("merge", "tag"):
            assert ReleaseFlow.NOT_DONE_LINE.format(step=step) in text
        for name in ("pypi", "cli"):
            assert ReleaseFlow.PUBLISH_LINE.split("{command}")[0].format(name=name).strip() in text
        assert ReleaseFlow.PUBLISH_LINE.split("{command}")[0].format(name="sources").strip() not in text
        assert "git tag v1.0.0" in text
        assert pack.publications() == []
        assert not pack.index.exists()
        assert state(root) == before

    @pytest.mark.parametrize(
        ("forced_version", "fail_build", "fail_suite", "error"),
        [
            (None, True, False, SEReleaseBuildFailed),
            ("9.9.9", False, False, SEArtefactVersionMismatchError),
            (None, False, True, SEReleaseSuiteFailed),
        ],
    )
    def test_a_release_that_fails_leaves_no_document_tag_or_branch_and_the_definition_failed(
        self,
        forced_version: Optional[str],
        fail_build: bool,
        fail_suite: bool,
        error: Type[SEError],
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
        state: Callable[[Path], Dict[str, str]],
    ) -> None:
        pack = StandInPack(tmp_path, forced_version=forced_version, fail_build=fail_build, fail_suite=fail_suite)
        root = pack.project()
        before = state(root)
        probe = probe_of()

        with pytest.raises(error):
            self._release(root, pack, probe)

        assert not (root / "docs" / "releases").exists()
        assert not (root / "CHANGELOG.md").exists()
        assert state(root) == before
        assert self._definition_line("failed") in words(probe)
        assert pack.publications() == []

    @pytest.mark.parametrize(("artefacts", "declared"), [("none", True), ("", False)])
    def test_with_no_artefact_nothing_is_built_or_published_and_the_note_says_so(
        self,
        artefacts: str,
        declared: bool,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
        words: Callable[[TtyProbe], str],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project(artefacts=artefacts, declared=declared)
        probe = probe_of()

        code = self._release(root, pack, probe)

        assert code == ExitCode.SUCCESS
        assert "No artefact was built." in (root / self.NOTES).read_text(encoding="utf-8")
        assert pack.builds() == []
        assert pack.publications() == []
        assert not (root / "artefacts").exists()
        assert ReleaseFlow.PUBLISH_LINE.split("{name}")[0].strip() not in words(probe)

    def test_two_builds_of_one_tree_give_the_same_list_and_names(
        self,
        tmp_path: Path,
        probe_of: Callable[..., TtyProbe],
    ) -> None:
        pack = StandInPack(tmp_path)
        root = pack.project()
        self._release(root, pack, probe_of())
        first = (self._names(root), (root / self.LISTED).read_bytes())
        shutil.rmtree(root / "artefacts")

        self._release(root, pack, probe_of())

        assert (self._names(root), (root / self.LISTED).read_bytes()) == first
