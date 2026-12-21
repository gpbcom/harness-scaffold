from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.module.qa.persona.inventory.inventory import PersonaInventory
from hscaffold.model.module.qa.persona.persona import QaPersona
from hscaffold.module.qa.persona.exception import SEPersonaStoreUnreadable, SEPersonaStoreUnwritable
from hscaffold.module.qa.persona.store.store import PersonaStore


def a_persona(persona_id: str, name: str = "Field technician") -> QaPersona:
    return QaPersona.model_validate(
        {
            "id": persona_id,
            "spec-name": name,
            "spec-refs": ["U03", "UC-A1-04"],
            "kind": "direct",
            "surfaces": ["gui"],
            "skill": "intermediate",
            "language": "en-GB",
            "device": {"viewport": [1366, 768]},
            "vocabulary": ["work order"],
            "never-does": ["use the console"],
            "habits": ["keyboard first"],
            "priority": "pilot",
            "status": "approved",
        }
    )


def an_inventory(ids: List[str]) -> PersonaInventory:
    return PersonaInventory.model_validate({"checksum": "a" * 64, "personas": ids})


def the_files(folder: Path) -> Dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(folder.iterdir())}


class TestPersonaStore:
    def test_dump_gives_kebab_case_keys_in_field_order(self, tmp_path: Path) -> None:
        text = PersonaStore(tmp_path).dump(a_persona("field-technician"))
        lines = text.splitlines()
        assert lines[0] == "id: field-technician"
        assert lines[1] == "spec-name: Field technician"
        assert "spec-refs:" in text
        assert "never-does:" in text
        assert "_" not in "".join(line.split(":")[0] for line in lines if not line.startswith((" ", "-")))

    def test_dump_gives_the_same_text_twice(self, tmp_path: Path) -> None:
        store = PersonaStore(tmp_path)
        persona = a_persona("field-technician")
        assert store.dump(persona) == store.dump(persona)
        assert "\r" not in store.dump(persona)

    def test_write_creates_the_folder_and_every_file(self, tmp_path: Path) -> None:
        folder = tmp_path / "qa" / "personas"
        store = PersonaStore(folder)
        personas = [a_persona("zeta"), a_persona("alpha")]
        written = store.write(personas, an_inventory(["alpha", "zeta"]))
        assert written == sorted(written)
        assert [path.name for path in written] == ["alpha.yaml", "index.yaml", "zeta.yaml"]
        assert all(path.parent == folder for path in written)
        for path in written:
            assert b"\r" not in path.read_bytes()
        assert (folder / "alpha.yaml").read_bytes() == store.dump(personas[1]).encode("utf-8")

    def test_write_stores_the_inventory_in_the_index(self, tmp_path: Path) -> None:
        store = PersonaStore(tmp_path)
        inventory = an_inventory(["alpha"])
        store.write([a_persona("alpha")], inventory)
        assert (tmp_path / "index.yaml").read_bytes() == store.dump(inventory).encode("utf-8")

    def test_a_second_write_of_the_same_data_writes_nothing(self, tmp_path: Path) -> None:
        store = PersonaStore(tmp_path)
        personas = [a_persona("alpha"), a_persona("zeta")]
        inventory = an_inventory(["alpha", "zeta"])
        store.write(personas, inventory)
        before = the_files(tmp_path)
        for path in tmp_path.iterdir():
            os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        times = {path.name: path.stat().st_mtime_ns for path in tmp_path.iterdir()}
        assert store.write(personas, inventory) == []
        assert the_files(tmp_path) == before
        assert {path.name: path.stat().st_mtime_ns for path in tmp_path.iterdir()} == times

    def test_a_changed_persona_is_the_only_file_rewritten(self, tmp_path: Path) -> None:
        store = PersonaStore(tmp_path)
        inventory = an_inventory(["alpha", "zeta"])
        store.write([a_persona("alpha"), a_persona("zeta")], inventory)
        written = store.write([a_persona("alpha"), a_persona("zeta", "Buyer")], inventory)
        assert [path.name for path in written] == ["zeta.yaml"]

    def test_write_leaves_an_extra_existing_record_alone(self, tmp_path: Path) -> None:
        extra = tmp_path / "extra.yaml"
        extra.write_bytes(b"id: extra\n")
        written = PersonaStore(tmp_path).write([a_persona("alpha")], an_inventory(["alpha"]))
        assert extra.read_bytes() == b"id: extra\n"
        assert extra not in written

    def test_records_reads_them_back_sorted_by_id(self, tmp_path: Path) -> None:
        store = PersonaStore(tmp_path)
        store.write([a_persona("zeta"), a_persona("alpha")], an_inventory(["alpha", "zeta"]))
        records = store.records()
        assert [record.id for record in records] == ["alpha", "zeta"]
        assert records[0] == a_persona("alpha")

    def test_records_ignores_the_index(self, tmp_path: Path) -> None:
        store = PersonaStore(tmp_path)
        store.write([a_persona("alpha")], an_inventory(["alpha"]))
        assert len(store.records()) == 1

    def test_records_of_a_missing_folder_is_empty(self, tmp_path: Path) -> None:
        assert PersonaStore(tmp_path / "missing").records() == []

    def test_inventory_reads_the_index_back(self, tmp_path: Path) -> None:
        store = PersonaStore(tmp_path)
        inventory = an_inventory(["alpha", "zeta"])
        store.write([a_persona("alpha"), a_persona("zeta")], inventory)
        assert store.inventory() == inventory

    def test_inventory_is_none_when_the_index_is_missing(self, tmp_path: Path) -> None:
        assert PersonaStore(tmp_path).inventory() is None
        assert PersonaStore(tmp_path / "missing").inventory() is None

    def test_records_refuses_a_record_that_is_no_yaml(self, tmp_path: Path) -> None:
        (tmp_path / "broken.yaml").write_bytes(b"id: [unclosed\n")
        with pytest.raises(SEPersonaStoreUnreadable):
            PersonaStore(tmp_path).records()

    def test_records_refuses_a_record_the_model_refuses(self, tmp_path: Path) -> None:
        (tmp_path / "bad.yaml").write_bytes(b"id: bad\nunknown-key: 1\n")
        with pytest.raises(SEPersonaStoreUnreadable):
            PersonaStore(tmp_path).records()

    @pytest.mark.parametrize("content", [b"checksum: nope\npersonas: []\n", b"checksum: [unclosed\n", b"- a\n- b\n"])
    def test_inventory_refuses_an_invalid_index(self, tmp_path: Path, content: bytes) -> None:
        (tmp_path / "index.yaml").write_bytes(content)
        with pytest.raises(SEPersonaStoreUnreadable):
            PersonaStore(tmp_path).inventory()

    def test_write_refuses_a_folder_that_is_a_file(self, tmp_path: Path) -> None:
        folder = tmp_path / "personas"
        folder.write_bytes(b"not a folder")
        with pytest.raises(SEPersonaStoreUnwritable):
            PersonaStore(folder).write([a_persona("alpha")], an_inventory(["alpha"]))
