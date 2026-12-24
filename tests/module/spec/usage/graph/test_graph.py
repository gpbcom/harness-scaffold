from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence

import pytest

from hscaffold.model.module.spec.usage.line.line import CitedLine
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.graph.graph import CitationGraph


class TestCitationGraph:
    BUYER = "01-users/personas/u01-buyer.md"
    SELLER = "01-users/personas/u02-seller.md"
    ENTITY = "02-functional/f04-x/data/e-f4-01-customer.md"
    USE_CASE = "02-functional/f04-x/use-cases/uc-f4-01-order.md"
    RULE = "02-functional/f04-x/business-rules/br-f4-01-limit.md"
    SCREEN = "02-functional/f04-x/screens/s-f4-01-basket.md"
    FLOW = "02-functional/f04-x/flows/fl-f4-01-checkout.md"

    def _tree(self, folder: Path, pages: Dict[str, str]) -> SpecTree:
        specs = folder / "docs" / "specs"
        for relative, text in pages.items():
            path = specs / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        tree = SpecTree(specs)
        for path in reversed(tree.paths()):
            tree.add(path)
        return tree

    def _page(self, tree: SpecTree, relative: str) -> SpecDocument:
        return next(document for document in tree.documents if document.relative == relative)

    def _relatives(self, documents: List[SpecDocument]) -> List[str]:
        return [document.relative for document in documents]

    def test_a_graph_keeps_the_tree_it_reads(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {self.BUYER: "# U01 Buyer\n"})
        assert CitationGraph(tree).tree is tree

    def test_the_pages_of_a_kind_are_those_alone_sorted_by_path(self, tmp_path: Path) -> None:
        tree = self._tree(
            tmp_path,
            {
                self.SELLER: "# U02 Seller\n",
                self.BUYER: "# U01 Buyer\n",
                self.ENTITY: "# E-F4-01 Customer\n",
                "01-users/personas/README.md": "# Personas\n",
            },
        )
        assert self._relatives(CitationGraph(tree).of_kind("u")) == [self.BUYER, self.SELLER]

    @pytest.mark.parametrize(
        ("code", "relative"), [("e", ENTITY), ("uc", USE_CASE), ("br", RULE)], ids=["entity", "use-case", "rule"]
    )
    def test_each_kind_code_lists_its_own_pages(self, tmp_path: Path, code: str, relative: str) -> None:
        tree = self._tree(
            tmp_path,
            {self.ENTITY: "# Customer\n", self.USE_CASE: "# Order\n", self.RULE: "# Limit\n"},
        )
        assert self._relatives(CitationGraph(tree).of_kind(code)) == [relative]

    def test_the_citations_give_each_citing_line_its_ids_once_in_order_of_appearance(self, tmp_path: Path) -> None:
        text = (
            "# UC-F4-01 Order\n\nU02 orders E-F4-01 with U01, then U02 again.\nNothing is cited here.\nSee BR-F4-01.\n"
        )
        tree = self._tree(tmp_path, {self.USE_CASE: text})
        citations = CitationGraph(tree).citations(self._page(tree, self.USE_CASE))
        assert citations == [
            CitedLine(line=3, spec_ids=["U02", "E-F4-01", "U01"]),
            CitedLine(line=5, spec_ids=["BR-F4-01"]),
        ]

    def test_the_own_id_of_a_page_is_left_out(self, tmp_path: Path) -> None:
        text = "# UC-F4-01 Order\n\nUC-F4-01 is done by U01.\nUC-F4-01 only.\n"
        tree = self._tree(tmp_path, {self.USE_CASE: text})
        assert CitationGraph(tree).citations(self._page(tree, self.USE_CASE)) == [CitedLine(line=3, spec_ids=["U01"])]

    @pytest.mark.parametrize(
        "body",
        ["```text\nU01\n```\n", "The code `U01` is not cited.\n", "<!-- U01 -->\n"],
        ids=["fence", "inline-code", "comment"],
    )
    def test_an_id_in_code_or_a_comment_is_not_cited(self, tmp_path: Path, body: str) -> None:
        tree = self._tree(tmp_path, {self.USE_CASE: f"# Order\n\n{body}"})
        graph = CitationGraph(tree)
        assert graph.citations(self._page(tree, self.USE_CASE)) == []
        assert graph.citers("U01") == []

    def test_the_cited_ids_are_the_union_of_the_lines(self, tmp_path: Path) -> None:
        text = "# Order\n\nU01 and E-F4-01.\nU01 and U02.\n"
        tree = self._tree(tmp_path, {self.USE_CASE: text})
        assert CitationGraph(tree).cited(self._page(tree, self.USE_CASE)) == {"U01", "U02", "E-F4-01"}

    def test_a_page_that_cites_nothing_has_no_cited_id(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {self.USE_CASE: "# Order\n\nNothing.\n"})
        assert CitationGraph(tree).cited(self._page(tree, self.USE_CASE)) == set()

    def test_the_citers_of_an_id_are_listed_sorted_by_path(self, tmp_path: Path) -> None:
        tree = self._tree(
            tmp_path,
            {
                self.BUYER: "# U01 Buyer\n\nU01 is me.\n",
                self.USE_CASE: "# Order\n\nU01.\n",
                self.RULE: "# Limit\n\nU01.\n",
                self.SCREEN: "# Basket\n\nU01.\n",
                self.ENTITY: "# Customer\n\nU02.\n",
            },
        )
        citers = CitationGraph(tree).citers("U01")
        assert self._relatives(citers) == [self.RULE, self.SCREEN, self.USE_CASE]

    def test_a_readme_is_not_a_citing_page(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {self.BUYER: "# Buyer\n", "01-users/README.md": "# Users\n\nU01.\n"})
        assert CitationGraph(tree).citers("U01") == []

    @pytest.mark.parametrize(
        ("codes", "expected"),
        [(("uc", "br"), [RULE, USE_CASE]), (["uc"], [USE_CASE]), (None, [RULE, FLOW, SCREEN, USE_CASE])],
        ids=["use-cases-and-rules", "use-cases", "every-kind"],
    )
    def test_the_citers_are_kept_to_the_given_kinds(
        self, tmp_path: Path, codes: Optional[Sequence[str]], expected: List[str]
    ) -> None:
        tree = self._tree(
            tmp_path,
            {
                self.USE_CASE: "# Order\n\nU01.\n",
                self.RULE: "# Limit\n\nU01.\n",
                self.SCREEN: "# Basket\n\nU01.\n",
                self.FLOW: "# Checkout\n\nU01.\n",
            },
        )
        assert self._relatives(CitationGraph(tree).citers("U01", codes)) == expected

    def test_a_page_cited_only_by_a_screen_or_a_flow_has_no_use_or_rule_citer(self, tmp_path: Path) -> None:
        tree = self._tree(
            tmp_path,
            {self.BUYER: "# Buyer\n", self.SCREEN: "# Basket\n\nU01.\n", self.FLOW: "# Checkout\n\nU01.\n"},
        )
        graph = CitationGraph(tree)
        assert graph.citers("U01", ("uc", "br")) == []
        assert self._relatives(graph.citers("U01")) == [self.FLOW, self.SCREEN]
