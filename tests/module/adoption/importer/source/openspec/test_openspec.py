from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.importer.exception import SEImporterLayoutUnknown, SEImporterSourceUnreadable
from hscaffold.module.adoption.importer.source.openspec.openspec import OpenSpecReader
from tests.module.adoption.importer.source.helpers import hash_tree, write_file, write_openspec_project


class TestOpenSpec:
    def test_the_reading_names_its_source(self, tmp_path: Path) -> None:
        assert OpenSpecReader().read(write_openspec_project(tmp_path)).source == ImportSource.OPENSPEC

    def test_the_items_are_found_in_file_order(self, tmp_path: Path) -> None:
        reading = OpenSpecReader().read(write_openspec_project(tmp_path))
        assert [item.source_id for item in reading.items] == ["auth/Login", "auth/Logout", "change/tidy-docs"]

    def test_a_requirement_becomes_an_item_with_its_text(self, tmp_path: Path) -> None:
        item = OpenSpecReader().read(write_openspec_project(tmp_path)).items[0]
        assert item.source_id == "auth/Login"
        assert item.kind == "br"
        assert item.title == "Login"
        assert item.text == "The system SHALL let a user log in.\nIt MUST reject a wrong password."
        assert item.file == "openspec/specs/auth/spec.md"
        assert item.line == 5
        assert item.reason is None

    def test_a_requirement_with_no_text_has_no_kind_and_its_reason(self, tmp_path: Path) -> None:
        item = OpenSpecReader().read(write_openspec_project(tmp_path)).items[1]
        assert item.source_id == "auth/Logout"
        assert item.kind is None
        assert item.title == "Logout"
        assert item.text == "Logout"
        assert item.file == "openspec/specs/auth/spec.md"
        assert item.line == 9
        assert item.reason == "The requirement states no text."

    def test_capabilities_are_read_sorted(self, tmp_path: Path) -> None:
        write_file(tmp_path / "openspec" / "specs" / "billing" / "spec.md", "### Requirement: Pay\nPay now.\n")
        write_file(tmp_path / "openspec" / "specs" / "auth" / "spec.md", "### Requirement: Login\nLog in.\n")
        ids = [item.source_id for item in OpenSpecReader().read(tmp_path).items]
        assert ids == ["auth/Login", "billing/Pay"]

    def test_the_changes_are_listed_with_archive_left_out(self, tmp_path: Path) -> None:
        reading = OpenSpecReader().read(write_openspec_project(tmp_path))
        assert [change.name for change in reading.changes] == ["add-2fa"]

    def test_a_change_lists_its_added_modified_and_removed_requirements(self, tmp_path: Path) -> None:
        change = OpenSpecReader().read(write_openspec_project(tmp_path)).changes[0]
        assert change.file == "openspec/changes/add-2fa"
        assert change.added == ["auth/Two-factor code"]
        assert change.modified == ["auth/Login"]
        assert change.removed == ["auth/Remember me"]

    def test_a_change_with_no_section_becomes_an_item_with_no_kind(self, tmp_path: Path) -> None:
        item = OpenSpecReader().read(write_openspec_project(tmp_path)).items[2]
        assert item.source_id == "change/tidy-docs"
        assert item.kind is None
        assert item.title == "tidy-docs"
        assert item.text == "tidy-docs"
        assert item.file == "openspec/changes/tidy-docs"
        assert item.line == 1
        assert item.reason == "The change states no added, modified or removed requirement."

    def test_an_archived_change_is_neither_a_change_nor_an_item(self, tmp_path: Path) -> None:
        reading = OpenSpecReader().read(write_openspec_project(tmp_path))
        assert all("archive" not in change.file for change in reading.changes)
        assert all("archive" not in item.source_id and "Old thing" not in item.source_id for item in reading.items)

    def test_the_changes_are_read_sorted(self, tmp_path: Path) -> None:
        for name in ["zeta", "alpha"]:
            write_file(
                tmp_path / "openspec" / "changes" / name / "specs" / "auth" / "spec.md",
                "## ADDED Requirements\n\n### Requirement: One\nText.\n",
            )
        reading = OpenSpecReader().read(tmp_path)
        assert [change.name for change in reading.changes] == ["alpha", "zeta"]

    def test_the_sample_is_byte_identical_after_the_read(self, tmp_path: Path) -> None:
        write_openspec_project(tmp_path)
        before = hash_tree(tmp_path)
        OpenSpecReader().read(tmp_path)
        assert hash_tree(tmp_path) == before

    def test_a_missing_folder_raises_the_layout_error_naming_the_layouts(self, tmp_path: Path) -> None:
        with pytest.raises(SEImporterLayoutUnknown) as raised:
            OpenSpecReader().read(tmp_path)
        message = raised.value.message
        assert "openspec" in message
        assert '"bmad"' in message
        assert '"openspec"' in message

    def test_an_openspec_folder_with_no_marker_raises_the_layout_error(self, tmp_path: Path) -> None:
        write_file(tmp_path / "openspec" / "README.md", "# Nothing\n")
        with pytest.raises(SEImporterLayoutUnknown):
            OpenSpecReader().read(tmp_path)

    def test_a_file_that_is_not_utf_8_raises_the_unreadable_error(self, tmp_path: Path) -> None:
        write_openspec_project(tmp_path)
        (tmp_path / "openspec" / "specs" / "auth" / "spec.md").write_bytes(b"### Requirement: caf\xe9 \xff\xfe\n")
        with pytest.raises(SEImporterSourceUnreadable):
            OpenSpecReader().read(tmp_path)
