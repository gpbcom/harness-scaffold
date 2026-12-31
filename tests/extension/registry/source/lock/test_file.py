from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceLockError, SEPackSourceWriteError
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin


def pin(kind: str, name: str, previous: str = "") -> PackPin:
    return PackPin(
        kind=PackKind(kind),
        name=name,
        source="https://example.org/team/" + name,
        version="1.2.0",
        engine=">=0.1",
        signature=PackPin.UNSIGNED,
        hash="sha256:" + "ab" * 32,
        previous=previous if previous else None,
    )


def extension_pin(name: str, base: str) -> PackPin:
    return PackPin.model_validate({**pin("rule", name).model_dump(mode="json"), "base": base})


def lock_of(*pins: PackPin) -> PackLock:
    return PackLock(packs=list(pins))


class TestPackLockFile:
    def test_the_file_name_is_pinned(self) -> None:
        assert PackLockFile.FILE_NAME == "hscaffold.lock"

    def test_the_location_is_at_the_project_root(self, tmp_path: Path) -> None:
        assert PackLockFile().location(tmp_path) == tmp_path / "hscaffold.lock"

    def test_a_missing_file_reads_as_an_empty_lock(self, tmp_path: Path) -> None:
        assert PackLockFile().read(tmp_path) == PackLock()

    def test_an_empty_lock_renders_as_an_empty_list(self) -> None:
        assert PackLockFile().render(PackLock()) == "packs: []\n"

    def test_a_lock_round_trips_through_write_and_read(self, tmp_path: Path) -> None:
        lock = lock_of(pin("workflow", "default", "1.1.0"), pin("agent", "lead"))
        file = PackLockFile()
        file.write(tmp_path, lock)
        assert file.read(tmp_path) == lock

    def test_the_written_text_is_the_rendered_text_in_utf8_with_lf(self, tmp_path: Path) -> None:
        lock = lock_of(pin("workflow", "default"))
        file = PackLockFile()
        file.write(tmp_path, lock)
        data = (tmp_path / "hscaffold.lock").read_bytes()
        assert data == file.render(lock).encode("utf-8")
        assert b"\r" not in data
        assert data.endswith(b"\n")
        assert not data.endswith(b"\n\n")

    def test_the_pins_are_sorted_by_kind_then_name(self) -> None:
        lock = lock_of(pin("workflow", "beta"), pin("agent", "zed"), pin("workflow", "alpha"), pin("agent", "lead"))
        text = PackLockFile().render(lock)
        names: List[str] = [
            line.split(":", 1)[1].strip() for line in text.splitlines() if line.strip().startswith(("- name:", "name:"))
        ]
        assert names == ["lead", "zed", "alpha", "beta"]

    def test_the_keys_of_a_pin_are_sorted_and_the_top_key_is_packs(self) -> None:
        text = PackLockFile().render(lock_of(pin("workflow", "default", "1.1.0")))
        keys = [line.strip().lstrip("- ").split(":", 1)[0] for line in text.splitlines()]
        assert keys[0] == "packs"
        assert keys[1:] == sorted(keys[1:])

    def test_a_field_that_is_none_is_left_out(self) -> None:
        assert "previous" not in PackLockFile().render(lock_of(pin("workflow", "default")))

    def test_a_pin_with_a_base_round_trips_through_write_and_read(self, tmp_path: Path) -> None:
        lock = lock_of(extension_pin("team", "default@1.4.0"), pin("rule", "default"))
        file = PackLockFile()
        file.write(tmp_path, lock)
        assert file.read(tmp_path) == lock
        assert [found.base for found in file.read(tmp_path).packs] == [None, "default@1.4.0"]

    def test_the_base_of_a_pin_is_written_among_the_sorted_keys(self) -> None:
        text = PackLockFile().render(lock_of(extension_pin("team", "default@1.4.0")))
        lines = [line.strip().lstrip("- ") for line in text.splitlines()]
        keys = [line.split(":", 1)[0] for line in lines]
        assert "base: default@1.4.0" in lines
        assert keys[1:] == sorted(keys[1:])

    def test_a_pin_without_a_base_has_no_base_key(self) -> None:
        text = PackLockFile().render(lock_of(pin("rule", "team")))
        assert "base:" not in text

    def test_rendering_twice_gives_the_same_text(self) -> None:
        lock = lock_of(pin("workflow", "default"), pin("agent", "lead"))
        assert PackLockFile().render(lock) == PackLockFile().render(lock)

    @pytest.mark.parametrize(
        "text",
        [
            "packs: [unclosed\n",
            "- just\n- a list\n",
            "packs: not-a-list\n",
            "packs:\n- kind: unknown-kind\n  name: x\n",
            "packs: []\nextra: key\n",
        ],
    )
    def test_an_invalid_lock_is_refused_naming_the_path(self, tmp_path: Path, text: str) -> None:
        (tmp_path / "hscaffold.lock").write_text(text, encoding="utf-8")
        with pytest.raises(SEPackSourceLockError) as caught:
            PackLockFile().read(tmp_path)
        assert str(tmp_path / "hscaffold.lock") in caught.value.cause

    def test_a_lock_that_is_not_utf8_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "hscaffold.lock").write_bytes(b"packs: \xff\xfe\n")
        with pytest.raises(SEPackSourceLockError):
            PackLockFile().read(tmp_path)

    def test_a_failed_write_is_refused_naming_the_lock_and_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        (tmp_path / "hscaffold.lock").mkdir()
        with pytest.raises(SEPackSourceWriteError) as caught:
            PackLockFile().write(tmp_path, lock_of(pin("workflow", "default")))
        assert str(tmp_path / "hscaffold.lock") in caught.value.cause
        assert [path.name for path in tmp_path.iterdir()] == ["hscaffold.lock"]

    def test_a_write_replaces_the_previous_lock(self, tmp_path: Path) -> None:
        file = PackLockFile()
        file.write(tmp_path, lock_of(pin("workflow", "default")))
        file.write(tmp_path, lock_of(pin("agent", "lead")))
        assert file.read(tmp_path) == lock_of(pin("agent", "lead"))
        assert [path.name for path in tmp_path.iterdir()] == ["hscaffold.lock"]
