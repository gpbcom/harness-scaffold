from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Tuple

# First-party imports
from hscaffold.model.module.spec.contradiction.citation.citation import LineCitation
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.model.module.spec.contradiction.vocabulary.vocabulary import ContradictionVocabulary
from hscaffold.module.spec.contradiction.pair.pair import CitingPairs
from hscaffold.module.spec.contradiction.value.value import StatementValues
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class TestCitingPairs:
    BOTH = "See UC-F4-01 and BR-F4-01."

    def _pairing(self, folder: Path, pages: Dict[str, str]) -> Tuple[CitingPairs, List[SpecDocument]]:
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in pages.items():
            (folder / name).write_text(text, encoding="utf-8")
        tree = SpecTree(folder)
        for path in tree.paths():
            tree.add(path)
        vocabulary = ContradictionVocabulary.model_validate(
            {
                "units": {"second": ["s", "second", "seconds"]},
                "limits": {"at-most": ["under"]},
                "modals": {"must": ["must"], "may": ["may"]},
            }
        )
        return CitingPairs(tree, StatementValues(vocabulary)), tree.pages()

    def _page(self, *lines: str) -> str:
        return "# Page\n\n" + "\n".join(lines) + "\n"

    def _timeout(self, seconds: int) -> str:
        return self._page(f"A timeout of {seconds} seconds. {self.BOTH}")

    def test_citations_list_each_line_with_its_sorted_ids(self, tmp_path: Path) -> None:
        pairing, pages = self._pairing(
            tmp_path / "specs",
            {"uc-f4-02-a.md": self._page("See UC-F4-01 and BR-F4-01 and UC-F4-01.", "Nothing here.", "See BR-F4-01.")},
        )
        assert pairing.citations(pages[0]) == [
            LineCitation(line=3, spec_ids=["BR-F4-01", "UC-F4-01"]),
            LineCitation(line=5, spec_ids=["BR-F4-01"]),
        ]

    def test_citations_leave_out_ids_in_code_spans_and_fences(self, tmp_path: Path) -> None:
        text = self._page("Cited `UC-F4-01` only in code, and BR-F4-01 outside.", "```", "UC-F4-01", "```")
        pairing, pages = self._pairing(tmp_path / "specs", {"uc-f4-02-a.md": text})
        assert pairing.citations(pages[0]) == [LineCitation(line=3, spec_ids=["BR-F4-01"])]

    def test_pages_sharing_two_ids_are_paired_with_the_first_by_relative_path(self, tmp_path: Path) -> None:
        pairing, pages = self._pairing(
            tmp_path / "specs",
            {"uc-f4-03-b.md": self._page(self.BOTH), "uc-f4-02-a.md": self._page(self.BOTH)},
        )
        pairs = pairing.pairs(list(reversed(pages)))
        assert [(first.relative, second.relative, shared) for first, second, shared in pairs] == [
            ("uc-f4-02-a.md", "uc-f4-03-b.md", ["BR-F4-01", "UC-F4-01"])
        ]

    def test_a_pair_sharing_one_id_is_left_out(self, tmp_path: Path) -> None:
        pairing, pages = self._pairing(
            tmp_path / "specs",
            {
                "uc-f4-02-a.md": self._page(self.BOTH),
                "uc-f4-03-b.md": self._page(self.BOTH),
                "uc-f4-04-c.md": self._page("See UC-F4-01."),
            },
        )
        assert [(first.relative, second.relative) for first, second, _ in pairing.pairs(pages)] == [
            ("uc-f4-02-a.md", "uc-f4-03-b.md")
        ]

    def test_two_lines_with_different_values_give_one_possible_candidate(self, tmp_path: Path) -> None:
        pairing, pages = self._pairing(
            tmp_path / "specs", {"uc-f4-02-a.md": self._timeout(5), "uc-f4-03-b.md": self._timeout(10)}
        )
        candidates = pairing.candidates(pages)
        assert len(candidates) == 1
        candidate = candidates[0]
        assert candidate.status is ContradictionStatus.POSSIBLE
        assert candidate.shared_ids == ["BR-F4-01", "UC-F4-01"]
        assert (candidate.first.page, candidate.first.line) == ("uc-f4-02-a.md", 3)
        assert (candidate.second.page, candidate.second.line) == ("uc-f4-03-b.md", 3)
        assert candidate.first.text == pages[0].lines[2].strip()
        assert candidate.second.text == pages[1].lines[2].strip()
        assert candidate.first.ids == ["BR-F4-01", "UC-F4-01"]
        assert [value.value for value in candidate.first.values] == ["5"]
        assert [value.value for value in candidate.second.values] == ["10"]

    def test_the_same_values_give_no_candidate(self, tmp_path: Path) -> None:
        pairing, pages = self._pairing(
            tmp_path / "specs", {"uc-f4-02-a.md": self._timeout(5), "uc-f4-03-b.md": self._timeout(5)}
        )
        assert pairing.candidates(pages) == []

    def test_values_on_a_line_citing_only_one_shared_id_give_no_candidate(self, tmp_path: Path) -> None:
        other = self._page("A timeout of 10 seconds. See UC-F4-01.", f"Elsewhere, a timeout of 5 seconds. {self.BOTH}")
        pairing, pages = self._pairing(tmp_path / "specs", {"uc-f4-02-a.md": self._timeout(5), "uc-f4-03-b.md": other})
        assert pairing.candidates(pages) == []

    def test_candidates_are_sorted_by_first_page_line_second_page_and_line(self, tmp_path: Path) -> None:
        first = self._page(f"Wait 5 seconds. {self.BOTH}", f"Wait 6 seconds. {self.BOTH}")
        pairing, pages = self._pairing(
            tmp_path / "specs",
            {"uc-f4-04-c.md": self._timeout(20), "uc-f4-03-b.md": self._timeout(10), "uc-f4-02-a.md": first},
        )
        candidates = pairing.candidates(list(reversed(pages)))
        keys = [(found.first.page, found.first.line, found.second.page, found.second.line) for found in candidates]
        assert keys == [
            ("uc-f4-02-a.md", 3, "uc-f4-03-b.md", 3),
            ("uc-f4-02-a.md", 3, "uc-f4-04-c.md", 3),
            ("uc-f4-02-a.md", 4, "uc-f4-03-b.md", 3),
            ("uc-f4-02-a.md", 4, "uc-f4-04-c.md", 3),
            ("uc-f4-03-b.md", 3, "uc-f4-04-c.md", 3),
        ]
