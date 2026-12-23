from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.graph.graph import CitationGraph
from hscaffold.module.spec.usage.scope.scope import OutOfScope


class TestOutOfScope:
    README = "02-functional/f04-x/README.md"
    PAGE = "02-functional/f04-x/use-cases/uc-f4-01-order.md"

    def _tree(self, folder: Path, pages: Dict[str, str]) -> SpecTree:
        specs = folder / "docs" / "specs"
        for relative, text in pages.items():
            path = specs / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        tree = SpecTree(specs)
        for path in tree.paths():
            tree.add(path)
        return tree

    def test_the_ids_cited_under_out_of_scope_in_a_readme_are_listed(self, tmp_path: Path) -> None:
        text = "# X\n\n## 🚫 Out of scope\n\n- U01, later.\n- E-F4-01 and U02.\n"
        tree = self._tree(tmp_path, {self.README: text})
        assert OutOfScope(tree).ids() == {"U01", "U02", "E-F4-01"}

    def test_a_given_graph_reads_the_same_ids(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {self.README: "# X\n\n## 🚫 Out of scope\n\nU01.\n"})
        assert OutOfScope(tree, CitationGraph(tree)).ids() == {"U01"}

    def test_the_sections_of_every_readme_are_joined(self, tmp_path: Path) -> None:
        tree = self._tree(
            tmp_path,
            {
                self.README: "# X\n\n## 🚫 Out of scope\n\nU01.\n",
                "02-functional/f05-y/README.md": "# Y\n\n## 🚫 Out of scope\n\nU02.\n",
            },
        )
        assert OutOfScope(tree).ids() == {"U01", "U02"}

    @pytest.mark.parametrize(
        "heading",
        ["## Out of scope", "## 🚫 OUT OF SCOPE", "## 🚫 Out of scope:"],
        ids=["no-icon", "upper-case", "punctuation"],
    )
    def test_the_heading_is_read_without_case_icons_and_punctuation(self, tmp_path: Path, heading: str) -> None:
        tree = self._tree(tmp_path, {self.README: f"# X\n\n{heading}\n\nU01.\n"})
        assert OutOfScope(tree).ids() == {"U01"}

    @pytest.mark.parametrize("heading", ["## In scope", "## Not out of scope"])
    def test_an_id_under_another_heading_is_not_out_of_scope(self, tmp_path: Path, heading: str) -> None:
        tree = self._tree(tmp_path, {self.README: f"# X\n\n{heading}\n\nU01.\n"})
        assert OutOfScope(tree).ids() == set()

    def test_an_id_in_a_page_that_is_not_a_readme_is_not_out_of_scope(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {self.PAGE: "# Order\n\n## 🚫 Out of scope\n\nU01.\n"})
        assert OutOfScope(tree).ids() == set()

    @pytest.mark.parametrize("closing", ["## Contents", "# Other"], ids=["same-level", "higher-level"])
    def test_the_section_ends_at_the_next_heading_of_the_same_or_a_higher_level(
        self, tmp_path: Path, closing: str
    ) -> None:
        text = f"# X\n\nU03.\n\n## 🚫 Out of scope\n\nU01.\n\n{closing}\n\nU02.\n"
        tree = self._tree(tmp_path, {self.README: text})
        assert OutOfScope(tree).ids() == {"U01"}

    def test_a_lower_heading_stays_in_the_section(self, tmp_path: Path) -> None:
        text = "# X\n\n## 🚫 Out of scope\n\n### Later\n\nU01.\n"
        tree = self._tree(tmp_path, {self.README: text})
        assert OutOfScope(tree).ids() == {"U01"}

    def test_a_tree_with_no_such_section_has_no_id_out_of_scope(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {self.README: "# X\n\nU01.\n", self.PAGE: "# Order\n\nU02.\n"})
        assert OutOfScope(tree).ids() == set()
