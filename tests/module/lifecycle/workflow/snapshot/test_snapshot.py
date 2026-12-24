from __future__ import annotations

# Standard library imports
import logging
import os
import re
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.module.lifecycle.workflow.exception import SEWorkflowSnapshotFailed
from hscaffold.module.lifecycle.workflow.snapshot.snapshot import PackSnapshot


def pin(kind: PackKind, name: str) -> PackPin:
    return PackPin(
        kind=kind,
        name=name,
        source="https://example.org/team/" + name,
        version="1.2.0",
        engine=">=0.1",
        signature=PackPin.UNSIGNED,
        hash="sha256:" + "ab" * 32,
    )


def pins() -> List[PackPin]:
    return [pin(PackKind.WORKFLOW, "default"), pin(PackKind.CATALOGUE, "models")]


def fill(root: Path, packs: List[PackPin]) -> None:
    for item in packs:
        folder = PackStore(root).folder(item.kind, item.name)
        (folder / "nested").mkdir(parents=True)
        (folder / "hscaffold-pack.yaml").write_bytes(f"name: {item.name}\r\n".encode())
        (folder / "nested" / "data.bin").write_bytes(b"\x00\xff" + item.name.encode("utf-8"))


def set_up(root: Path) -> List[PackPin]:
    packs = pins()
    PackLockFile().write(root, PackLock(packs=packs))
    lock = PackLockFile().location(root)
    lock.write_bytes(lock.read_bytes() + b"# kept by hand\r\n")
    fill(root, packs)
    return packs


def content(root: Path) -> Dict[str, bytes]:
    found = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if path.is_file() and not any(part.startswith(PackSnapshot.FOLDER_PREFIX) for part in relative.parts):
            found[relative.as_posix()] = path.read_bytes()
    return found


def change(root: Path, packs: List[PackPin]) -> None:
    PackLockFile().write(root, PackLock())
    for item in packs:
        folder = PackStore(root).folder(item.kind, item.name)
        (folder / "hscaffold-pack.yaml").write_bytes(b"changed\n")
        (folder / "nested" / "data.bin").unlink()
        (folder / "added.yaml").write_bytes(b"added\n")


def snapshots(root: Path) -> List[Path]:
    return sorted((root / ".hscaffold").glob(PackSnapshot.FOLDER_PREFIX + "*"))


class TestPackSnapshot:
    def test_the_folder_prefix_is_pinned(self) -> None:
        assert PackSnapshot.FOLDER_PREFIX == "snapshot-"

    def test_nothing_is_taken_when_the_snapshot_is_created(self, tmp_path: Path) -> None:
        snapshot = PackSnapshot(tmp_path)
        assert snapshot.root == tmp_path
        assert snapshot.folder is None
        assert not (tmp_path / ".hscaffold").exists()

    def test_take_copies_into_a_new_folder_named_with_eight_hex_digits(self, tmp_path: Path) -> None:
        packs = set_up(tmp_path)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        assert snapshot.folder is not None
        assert snapshots(tmp_path) == [snapshot.folder]
        assert re.fullmatch(r"snapshot-[0-9a-f]{8}", snapshot.folder.name)

    def test_restore_gives_back_the_exact_bytes_of_the_lock_and_of_every_file(self, tmp_path: Path) -> None:
        packs = set_up(tmp_path)
        before = content(tmp_path)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        change(tmp_path, packs)
        assert content(tmp_path) != before
        snapshot.restore()
        assert content(tmp_path) == before
        assert snapshots(tmp_path) == []

    def test_restore_brings_back_a_pack_folder_removed_after_take(self, tmp_path: Path) -> None:
        packs = set_up(tmp_path)
        before = content(tmp_path)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        PackStore(tmp_path).delete(PackKind.WORKFLOW, "default")
        PackLockFile().location(tmp_path).unlink()
        snapshot.restore()
        assert content(tmp_path) == before

    def test_restore_removes_a_lock_that_did_not_exist_at_take(self, tmp_path: Path) -> None:
        packs = pins()
        fill(tmp_path, packs)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        PackLockFile().write(tmp_path, PackLock(packs=packs))
        snapshot.restore()
        assert not PackLockFile().location(tmp_path).exists()
        assert snapshots(tmp_path) == []

    def test_restore_removes_a_pack_folder_that_did_not_exist_at_take(self, tmp_path: Path) -> None:
        packs = pins()
        PackLockFile().write(tmp_path, PackLock())
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        fill(tmp_path, packs)
        snapshot.restore()
        store = PackStore(tmp_path)
        assert [store.folder(item.kind, item.name).exists() for item in packs] == [False, False]
        assert snapshots(tmp_path) == []

    def test_restore_leaves_a_pack_that_was_not_asked_for_as_it_is(self, tmp_path: Path) -> None:
        packs = set_up(tmp_path)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs[:1])
        change(tmp_path, packs)
        other = PackStore(tmp_path).folder(packs[1].kind, packs[1].name)
        changed = content(other)
        snapshot.restore()
        assert content(other) == changed

    def test_restore_without_take_does_nothing(self, tmp_path: Path) -> None:
        set_up(tmp_path)
        before = content(tmp_path)
        PackSnapshot(tmp_path).restore()
        assert content(tmp_path) == before
        assert snapshots(tmp_path) == []

    def test_discard_removes_the_snapshot_folder_and_is_safe_twice(self, tmp_path: Path) -> None:
        packs = set_up(tmp_path)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        change(tmp_path, packs)
        changed = content(tmp_path)
        snapshot.discard()
        snapshot.discard()
        assert snapshots(tmp_path) == []
        assert content(tmp_path) == changed

    def test_discard_without_take_does_nothing(self, tmp_path: Path) -> None:
        set_up(tmp_path)
        before = content(tmp_path)
        PackSnapshot(tmp_path).discard()
        assert content(tmp_path) == before

    def test_discard_after_restore_keeps_what_was_restored(self, tmp_path: Path) -> None:
        packs = set_up(tmp_path)
        before = content(tmp_path)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        change(tmp_path, packs)
        snapshot.restore()
        snapshot.discard()
        assert content(tmp_path) == before
        assert snapshots(tmp_path) == []

    def test_the_content_of_a_file_is_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        packs = set_up(tmp_path)
        folder = PackStore(tmp_path).folder(packs[0].kind, packs[0].name)
        (folder / "token.yaml").write_bytes(b"typed-value-never-logged")
        caplog.set_level(logging.DEBUG)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        change(tmp_path, packs)
        snapshot.restore()
        assert "typed-value-never-logged" not in caplog.text

    @pytest.mark.skipif(
        os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), reason="File modes do not bind here."
    )
    @pytest.mark.parametrize(
        "unreadable",
        [".hscaffold/packs/workflow/default/nested/data.bin", "hscaffold.lock"],
    )
    def test_a_file_that_cannot_be_copied_is_named_and_no_snapshot_is_left(
        self, tmp_path: Path, unreadable: str
    ) -> None:
        packs = set_up(tmp_path)
        path = tmp_path / unreadable
        path.chmod(0)
        try:
            with pytest.raises(SEWorkflowSnapshotFailed) as raised:
                PackSnapshot(tmp_path).take(packs)
        finally:
            path.chmod(0o600)
        assert path.name in str(raised.value)
        assert snapshots(tmp_path) == []

    @pytest.mark.skipif(
        os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), reason="File modes do not bind here."
    )
    def test_a_lock_that_cannot_be_put_back_is_named(self, tmp_path: Path) -> None:
        packs = set_up(tmp_path)
        snapshot = PackSnapshot(tmp_path)
        snapshot.take(packs)
        change(tmp_path, packs)
        tmp_path.chmod(0o500)
        try:
            with pytest.raises(SEWorkflowSnapshotFailed) as raised:
                snapshot.restore()
        finally:
            tmp_path.chmod(0o700)
        assert PackLockFile.FILE_NAME in str(raised.value)
