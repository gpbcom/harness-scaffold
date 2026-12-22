from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.module.adoption.importer.exception import SEImporterLayoutUnknown, SEImporterSourceUnreadable
from hscaffold.module.adoption.importer.source.bmad.bmad import BmadReader
from tests.module.adoption.importer.source.helpers import hash_tree, write_bmad_project, write_file

ROADMAP_REASON = "A roadmap row is not a page of the specifications."


class TestBmad:
    def test_the_reading_names_its_source_and_has_no_change(self, tmp_path: Path) -> None:
        reading = BmadReader().read(write_bmad_project(tmp_path))
        assert reading.source == ImportSource.BMAD
        assert reading.changes == []

    def test_the_items_are_found_in_file_order(self, tmp_path: Path) -> None:
        reading = BmadReader().read(write_bmad_project(tmp_path))
        assert [item.source_id for item in reading.items] == [
            "FR1",
            "FR2",
            "NFR1",
            "epic-1",
            "epic-2",
            "brief",
            "architecture",
            "story-1.1",
        ]

    @pytest.mark.parametrize(
        ("index", "source_id", "kind", "text", "line"),
        [
            (0, "FR1", "br", "Users can log in.", 5),
            (1, "FR2", "br", "Users can log out.", 6),
            (2, "NFR1", "req", "Pages load in under two seconds.", 7),
        ],
    )
    def test_a_requirement_line_becomes_an_item_with_its_kind(
        self, index: int, source_id: str, kind: str, text: str, line: int, tmp_path: Path
    ) -> None:
        item = BmadReader().read(write_bmad_project(tmp_path)).items[index]
        assert item.source_id == source_id
        assert item.kind == kind
        assert item.title == text
        assert item.text == text
        assert item.file == "docs/prd.md"
        assert item.line == line
        assert item.reason is None

    @pytest.mark.parametrize(("index", "source_id", "line"), [(3, "epic-1", 9), (4, "epic-2", 11)])
    def test_an_epic_heading_becomes_an_item_with_no_kind(
        self, index: int, source_id: str, line: int, tmp_path: Path
    ) -> None:
        item = BmadReader().read(write_bmad_project(tmp_path)).items[index]
        assert item.source_id == source_id
        assert item.kind is None
        assert item.file == "docs/prd.md"
        assert item.line == line
        assert item.reason == ROADMAP_REASON
        assert item.text == item.title
        assert f"Epic {source_id[-1]}" in item.title

    @pytest.mark.parametrize(
        ("index", "source_id", "file", "reason", "name"),
        [
            (
                5,
                "brief",
                "docs/project-brief.md",
                "No page kind takes a project brief: an agent is needed to split it.",
                "project-brief",
            ),
            (
                6,
                "architecture",
                "docs/architecture.md",
                "An agent is needed to split the architecture into technical pages and decisions.",
                "architecture",
            ),
            (7, "story-1.1", "docs/stories/1.1.login.md", ROADMAP_REASON, "1.1.login"),
        ],
    )
    def test_a_whole_file_becomes_an_item_with_no_kind_and_its_reason(
        self, index: int, source_id: str, file: str, reason: str, name: str, tmp_path: Path
    ) -> None:
        item = BmadReader().read(write_bmad_project(tmp_path)).items[index]
        assert item.source_id == source_id
        assert item.kind is None
        assert item.file == file
        assert item.line == 1
        assert item.reason == reason
        assert name in item.title
        assert item.text == item.title

    def test_the_items_are_import_items(self, tmp_path: Path) -> None:
        reading = BmadReader().read(write_bmad_project(tmp_path))
        assert all(isinstance(item, ImportItem) for item in reading.items)

    def test_a_brief_file_is_read_when_there_is_no_project_brief(self, tmp_path: Path) -> None:
        write_file(tmp_path / "docs" / "prd.md", "FR1: One thing.\n")
        write_file(tmp_path / "docs" / "brief.md", "# Brief\n")
        items = BmadReader().read(tmp_path).items
        assert [item.source_id for item in items] == ["FR1", "brief"]
        assert items[1].file == "docs/brief.md"

    def test_stories_are_read_sorted(self, tmp_path: Path) -> None:
        write_file(tmp_path / "docs" / "prd.md", "FR1: One thing.\n")
        write_file(tmp_path / "docs" / "stories" / "2.1.pay.md", "# Pay\n")
        write_file(tmp_path / "docs" / "stories" / "1.2.logout.md", "# Logout\n")
        write_file(tmp_path / "docs" / "stories" / "1.1.login.md", "# Login\n")
        ids = [item.source_id for item in BmadReader().read(tmp_path).items]
        assert ids == ["FR1", "story-1.1", "story-1.2", "story-2.1"]

    def test_the_sample_is_byte_identical_after_the_read(self, tmp_path: Path) -> None:
        write_bmad_project(tmp_path)
        before = hash_tree(tmp_path)
        BmadReader().read(tmp_path)
        assert hash_tree(tmp_path) == before

    def test_a_missing_folder_raises_the_layout_error_naming_the_layouts(self, tmp_path: Path) -> None:
        with pytest.raises(SEImporterLayoutUnknown) as raised:
            BmadReader().read(tmp_path)
        message = raised.value.message
        assert "docs" in message
        assert '"bmad"' in message
        assert '"openspec"' in message

    def test_a_docs_folder_without_a_prd_raises_the_layout_error(self, tmp_path: Path) -> None:
        write_file(tmp_path / "docs" / "architecture.md", "# Architecture\n")
        with pytest.raises(SEImporterLayoutUnknown):
            BmadReader().read(tmp_path)

    def test_a_file_that_is_not_utf_8_raises_the_unreadable_error(self, tmp_path: Path) -> None:
        write_bmad_project(tmp_path)
        (tmp_path / "docs" / "prd.md").write_bytes(b"FR1: caf\xe9 \xff\xfe\n")
        with pytest.raises(SEImporterSourceUnreadable):
            BmadReader().read(tmp_path)
