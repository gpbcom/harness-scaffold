from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.ledger.ledger import GenerationLedger
from hscaffold.module.spec.generation.exception import (
    SESpecGenerationLedgerUnreadable,
    SESpecGenerationLedgerUnwritable,
)
from hscaffold.module.spec.generation.ledger.ledger import GenerationLedgerFile


def a_ledger() -> GenerationLedger:
    return GenerationLedger(
        record="docs/INTERVIEW.md",
        entries=[
            GenerationEntry(item_id="FT-01.1", spec_id="D-F1-01", path="docs/specs/d.md", digest="a" * 64),
            GenerationEntry(item_id="FT-03", spec_id="Q-F1-01", path="docs/specs/q.md"),
        ],
    )


class TestGenerationLedgerFile:
    def test_the_path_is_the_hidden_file_of_the_specs_folder(self, tmp_path: Path) -> None:
        assert GenerationLedgerFile.NAME == ".generation.json"
        assert GenerationLedgerFile().path(tmp_path) == tmp_path / ".generation.json"

    def test_an_absent_file_gives_an_empty_ledger(self, tmp_path: Path) -> None:
        ledger = GenerationLedgerFile().read(tmp_path, "docs/INTERVIEW.md")
        assert ledger == GenerationLedger(record="docs/INTERVIEW.md", entries=[])
        assert not (tmp_path / ".generation.json").exists()

    def test_a_written_ledger_is_read_back(self, tmp_path: Path) -> None:
        GenerationLedgerFile().write(tmp_path, a_ledger())
        assert GenerationLedgerFile().read(tmp_path, "docs/INTERVIEW.md") == a_ledger()

    def test_write_returns_true_then_false_and_leaves_the_file_unchanged(self, tmp_path: Path) -> None:
        file = GenerationLedgerFile()
        path = tmp_path / ".generation.json"
        assert file.write(tmp_path, a_ledger()) is True
        before = path.read_bytes()
        mtime = path.stat().st_mtime_ns
        assert file.write(tmp_path, a_ledger()) is False
        assert path.read_bytes() == before
        assert path.stat().st_mtime_ns == mtime

    def test_a_changed_ledger_is_written_again(self, tmp_path: Path) -> None:
        file = GenerationLedgerFile()
        file.write(tmp_path, a_ledger())
        changed = GenerationLedger(record="docs/INTERVIEW.md", entries=[])
        assert file.write(tmp_path, changed) is True
        assert file.read(tmp_path, "docs/INTERVIEW.md") == changed

    def test_the_file_is_utf_8_with_lf_and_kebab_case_keys(self, tmp_path: Path) -> None:
        GenerationLedgerFile().write(tmp_path, a_ledger())
        data = (tmp_path / ".generation.json").read_bytes()
        text = data.decode("utf-8")
        assert b"\r" not in data
        assert text.endswith("}\n")
        assert text == json.dumps(a_ledger().model_dump(mode="json", by_alias=True), indent=2) + "\n"
        assert "item-id" in text
        assert "spec-id" in text
        assert "item_id" not in text

    def test_no_temporary_file_is_left_beside_the_ledger(self, tmp_path: Path) -> None:
        GenerationLedgerFile().write(tmp_path, a_ledger())
        assert [item.name for item in tmp_path.iterdir()] == [".generation.json"]

    @pytest.mark.parametrize("content", [b"{not json", b"\xff\xfe\x00", b"[]", b'{"unknown-key": 1}', b'{"record": 5}'])
    def test_a_file_that_is_not_a_ledger_is_unreadable(self, tmp_path: Path, content: bytes) -> None:
        (tmp_path / ".generation.json").write_bytes(content)
        with pytest.raises(SESpecGenerationLedgerUnreadable) as caught:
            GenerationLedgerFile().read(tmp_path, "docs/INTERVIEW.md")
        assert ".generation.json" in caught.value.cause

    def test_a_ledger_cannot_be_written_into_a_missing_folder(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecGenerationLedgerUnwritable):
            GenerationLedgerFile().write(tmp_path / "missing", a_ledger())
