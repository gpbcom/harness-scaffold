from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.module.rule.pack.content.content import RulePackContent
from hscaffold.module.rule.pack.exception import SERulePackContentInvalidError
from tests.module.rule.pack.content.helpers import (
    BROKEN,
    CLEAN,
    PAGE_TEXT,
    command_enforcer,
    definition_text,
    pack_files,
    review_enforcer,
    write,
    write_index,
    write_pack,
    write_rule,
)


class TestRead:
    def _read(self, folder: Path, files: Optional[List[str]] = None) -> List[str]:
        names = pack_files(folder) if files is None else files
        return [rule.id for rule in RulePackContent().read(folder, names)]

    def test_the_rules_come_in_the_order_of_the_index(self, tmp_path: Path) -> None:
        write_pack(tmp_path, ["ACME-3", "ACME-1", "ACME-2"])
        assert self._read(tmp_path) == ["ACME-3", "ACME-1", "ACME-2"]

    def test_a_rule_holds_its_entry_its_page_and_its_definition(self, tmp_path: Path) -> None:
        write_pack(tmp_path)
        rule = RulePackContent().read(tmp_path, pack_files(tmp_path))[0]
        assert rule.entry.title == "A title for ACME-1"
        assert rule.page == PAGE_TEXT
        assert rule.definition.examples.broken == BROKEN
        assert rule.definition.examples.clean == CLEAN

    def test_the_payload_leaves_out_the_manifest_the_index_and_the_pages(self, tmp_path: Path) -> None:
        files = write_pack(tmp_path)
        assert RulePackContent().payload(files) == [
            "docs/review.md",
            "examples/broken.txt",
            "examples/clean.txt",
            "tools/check.py",
        ]

    def test_the_payload_is_sorted(self) -> None:
        assert RulePackContent().payload(["z.txt", "pages/A.md", "a/b.txt", "index.md"]) == ["a/b.txt", "z.txt"]

    def test_a_pack_without_an_index_is_refused(self, tmp_path: Path) -> None:
        files = write_pack(tmp_path)
        (tmp_path / "index.md").unlink()
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path, [name for name in files if name != "index.md"])
        assert "index.md" in error.value.message

    def test_an_empty_index_is_refused(self, tmp_path: Path) -> None:
        files = write_pack(tmp_path)
        write(tmp_path, "index.md", "# Rules\n")
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path, files)
        assert "index.md" in error.value.message

    def test_a_malformed_index_is_refused(self, tmp_path: Path) -> None:
        files = write_pack(tmp_path)
        write(tmp_path, "index.md", "- not an entry\n")
        with pytest.raises(SERulePackContentInvalidError):
            self._read(tmp_path, files)

    def test_a_retired_entry_is_refused_and_named(self, tmp_path: Path) -> None:
        write_pack(tmp_path, ["ACME-1", "ACME-2"])
        write_index(tmp_path, ["ACME-1", "ACME-2"], retired=["ACME-2"])
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path)
        assert "ACME-2" in error.value.message

    def test_a_missing_page_is_refused_and_named(self, tmp_path: Path) -> None:
        write_pack(tmp_path)
        (tmp_path / "pages" / "ACME-1.md").unlink()
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path)
        assert "ACME-1" in error.value.message

    def test_a_page_without_its_why_part_is_refused_and_named(self, tmp_path: Path) -> None:
        write_pack(tmp_path)
        page = PAGE_TEXT.replace("## Why\n\nIt is confusing.\n\n", "")
        write_rule(tmp_path, "ACME-1", page=page, definition=None)
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path)
        assert "ACME-1" in error.value.message
        assert "Why" in error.value.message

    def test_a_missing_rule_file_is_refused_and_named(self, tmp_path: Path) -> None:
        write_pack(tmp_path)
        (tmp_path / "pages" / "ACME-1.yaml").unlink()
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path)
        assert "ACME-1" in error.value.message

    @pytest.mark.parametrize("text", ["- just\n- a list\n", "id: [unclosed\n", "id: ACME-1\nenforcers: []\n"])
    def test_an_invalid_rule_file_is_refused_and_named(self, tmp_path: Path, text: str) -> None:
        write_pack(tmp_path)
        write_rule(tmp_path, "ACME-1", page=None, definition=text)
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path)
        assert "ACME-1" in error.value.message

    def test_a_rule_file_with_another_id_is_refused(self, tmp_path: Path) -> None:
        write_pack(tmp_path)
        write_rule(tmp_path, "ACME-1", page=None, definition=definition_text("ACME-9"))
        with pytest.raises(SERulePackContentInvalidError):
            self._read(tmp_path)

    @pytest.mark.parametrize("example", [BROKEN, CLEAN])
    def test_an_example_the_pack_does_not_hold_is_refused_and_named(self, tmp_path: Path, example: str) -> None:
        files = write_pack(tmp_path)
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path, [name for name in files if name != example])
        assert example in error.value.message

    def test_an_enforcer_path_the_pack_does_not_hold_is_refused_and_named(self, tmp_path: Path) -> None:
        files = write_pack(tmp_path, enforcers=[command_enforcer(), review_enforcer("docs/review.md")])
        with pytest.raises(SERulePackContentInvalidError) as error:
            self._read(tmp_path, [name for name in files if name != "docs/review.md"])
        assert "docs/review.md" in error.value.message
