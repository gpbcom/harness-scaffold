from __future__ import annotations

# First-party imports
from hscaffold.module.setup.interview.catalog.catalog import CatalogFile
from hscaffold.module.setup.interview.catalog.coverage.coverage import CoverageFile


class TestCoverageFileShipped:
    def test_the_shipped_mapping_covers_every_row_with_a_topic_the_catalogue_holds(self) -> None:
        lines = CoverageFile().uncovered(CoverageFile().load(), CatalogFile().load())

        assert lines == [], "\n".join(lines)

    def test_every_technical_topic_but_two_is_named_by_a_row(self) -> None:
        catalog = CatalogFile().load()
        named = {topic_id for row in CoverageFile().load().rows for topic_id in row.covered_by}

        missing = sorted(topic.id for topic in catalog.technical if topic.id not in named)

        assert missing == ["TT-26", "TT-76"]

    def test_the_shipped_mapping_has_the_rows_of_the_page_by_group(self) -> None:
        groups = [row.group for row in CoverageFile().load().rows]

        assert [groups.count(group) for group in (1, 2, 3, 4, 5)] == [143, 21, 108, 121, 179]

    def test_no_shipped_row_is_a_gap(self) -> None:
        assert [row.topic for row in CoverageFile().load().rows if row.is_gap] == []
