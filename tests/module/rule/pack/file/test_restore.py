from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.module.rule.pack.pack import RulePack
from hscaffold.model.module.rule.pack.snapshot.snapshot import RulePackSnapshot
from hscaffold.module.rule.pack.file.file import RulePackFiles
from tests.module.rule.pack.file.helpers import PACK, a_project, snapshot, write_pack


class TestRestore:
    @staticmethod
    def pack(version: str = "1.0.0") -> RulePack:
        return RulePack(name=PACK, version=version, source="registry", signature=None, rules=["PY-1"], off=[])

    def test_the_project_is_the_one_before_even_for_files_created_in_between(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        files = RulePackFiles(root)
        before = snapshot(root)
        saved = files.saved(files.paths(config, PACK, ["PY-1"]))

        write_pack(root, tmp_path)
        assert snapshot(root) != before
        files.restore(config, PACK, saved)

        assert snapshot(root) == before
        assert not (root / "rules" / "packs").exists()

    def test_a_file_changed_in_between_gets_its_bytes_back(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        files = RulePackFiles(root)
        write_pack(root, tmp_path)
        before = snapshot(root)
        saved = files.saved(files.paths(config, PACK, ["PY-1"]))

        files.remove(config, PACK, ["PY-1"], whole=True)
        files.restore(config, PACK, saved)

        assert snapshot(root) == before

    def test_saved_gives_one_snapshot_per_path_in_order_with_none_for_an_absent_one(self, tmp_path: Path) -> None:
        present = tmp_path / "present.txt"
        present.write_bytes(b"data")
        absent = tmp_path / "absent.txt"

        saved = RulePackFiles(tmp_path).saved([present, absent])
        reversed_saved = RulePackFiles(tmp_path).saved([absent, present])

        assert saved == [
            RulePackSnapshot(path=present, content=b"data"),
            RulePackSnapshot(path=absent, content=None),
        ]
        assert reversed_saved == saved[::-1]

    def test_record_writes_the_packs_and_keeps_the_other_keys(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("git:\n  host: github\n", encoding="utf-8")

        changed = RulePackFiles(tmp_path).record([self.pack()])

        text = (tmp_path / "harness.yaml").read_text(encoding="utf-8")
        assert changed is True
        assert "host: github" in text
        assert "packs:" in text
        assert PACK in text

    def test_record_gives_false_when_nothing_changes(self, tmp_path: Path) -> None:
        files = RulePackFiles(tmp_path)
        files.record([self.pack()])
        before = (tmp_path / "harness.yaml").read_bytes()

        changed = files.record([self.pack()])

        assert changed is False
        assert (tmp_path / "harness.yaml").read_bytes() == before

    def test_record_gives_true_when_a_version_changes(self, tmp_path: Path) -> None:
        files = RulePackFiles(tmp_path)
        files.record([self.pack()])

        assert files.record([self.pack("2.0.0")]) is True
        assert "2.0.0" in (tmp_path / "harness.yaml").read_text(encoding="utf-8")
