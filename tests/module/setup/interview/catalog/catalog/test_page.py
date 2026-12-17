from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.module.setup.interview.catalog.catalog import CatalogFile

PAGE = (
    Path(__file__).resolve().parents[6]
    / "docs"
    / "specs"
    / "02-functional"
    / "f11-requirements-interview"
    / "question-catalogue.md"
)

HEADING = re.compile(r'^### <a id="[^"]+"></a>((?:FT|TT)-\d\d) (.+)$')
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


class TestCatalogFilePage:
    @pytest.fixture
    def catalog(self) -> Catalog:
        return CatalogFile().load()

    @pytest.fixture
    def page(self) -> List[Tuple[str, str, List[Tuple[str, List[str]]]]]:
        return self._parse(PAGE.read_text(encoding="utf-8"))

    def _parse(self, text: str) -> List[Tuple[str, str, List[Tuple[str, List[str]]]]]:
        topics: List[Tuple[str, str, List[Tuple[str, List[str]]]]] = []
        for line in text.splitlines():
            match = HEADING.match(line)
            if match:
                topics.append((match.group(1), match.group(2).strip(), []))
            elif topics and line.startswith("| "):
                cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
                if cells[0] in ("Question", "---"):
                    continue
                topics[-1][2].append((self._plain(cells[0]), self._split(self._plain(cells[1]))))
        return topics

    def _plain(self, cell: str) -> str:
        return LINK.sub(r"\1", cell).strip()

    def _split(self, cell: str) -> List[str]:
        parts: List[str] = []
        depth = 0
        current = ""
        index = 0
        while index < len(cell):
            char = cell[index]
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            if depth == 0 and cell.startswith("; ", index):
                parts.append(current.strip())
                current = ""
                index += 2
                continue
            current += char
            index += 1
        parts.append(current.strip())
        return parts

    def test_the_page_holds_every_topic_of_the_catalogue(
        self, page: List[Tuple[str, str, List[Tuple[str, List[str]]]]]
    ) -> None:
        assert len(page) == 29 + 76

    def test_the_ids_and_titles_are_the_headings_of_the_page_in_order(
        self, catalog: Catalog, page: List[Tuple[str, str, List[Tuple[str, List[str]]]]]
    ) -> None:
        assert [(topic.id, topic.title) for topic in catalog.topics] == [(i, t) for i, t, _ in page]

    def test_the_questions_and_options_are_the_tables_of_the_page(
        self, catalog: Catalog, page: List[Tuple[str, str, List[Tuple[str, List[str]]]]]
    ) -> None:
        expected: Dict[str, List[Tuple[str, List[str]]]] = {i: rows for i, _, rows in page}
        for topic in catalog.topics:
            actual = [(q.text, [o.label for o in q.options]) for q in topic.questions]
            assert actual == expected[topic.id], topic.id
