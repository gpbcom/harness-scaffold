from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from tests.e2e.benchmark.catalog.criterion import Criterion
from tests.e2e.benchmark.claim.claim import ClaimCheck
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.row import ScoredCriterion


class TestClaimCheck:
    def _page(self, root: Path, name: str, text: str) -> Path:
        page = root / name
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(text, encoding="utf-8")
        return page

    def _root(self, root: Path, line: str) -> Path:
        self._page(root, "README.md", "# A project\n")
        self._page(root, "docs/guide.md", f"# A guide\n\n{line}\n")
        return root

    def _matrix(self, winner: Optional[str]) -> ScoreMatrix:
        criterion = Criterion(
            id="approval-gates",
            title="Approval gates",
            measure="count",
            better="higher",
            next_step="Build it.",
            nobody_wins=False,
        )
        row = ScoredCriterion(criterion=criterion, values={}, ranks={}, winner=winner)
        return ScoreMatrix(rows=[row], gaps=[], versions={}, usage={}, tracked=[])

    def test_a_claim_without_a_result_is_reported_with_its_page_and_line(self, tmp_path: Path) -> None:
        root = self._root(tmp_path, "Harness-Scaffold beats BMAD on approval gates.")
        assert ClaimCheck(root).claims(None) == ["docs/guide.md:3"]

    @pytest.mark.parametrize(
        "line",
        [
            "Harness-Scaffold beat BMAD.",
            "Harness-Scaffold beats OpenSpec.",
            "We outperform OpenSpec.",
            "Harness-Scaffold Outperforms bmad.",
            "It is BETTER THAN openspec.",
            "Harness-Scaffold wins against BMAD.",
            "Against OpenSpec, nothing is better than this.",
        ],
    )
    def test_each_wording_of_a_claim_is_reported(self, tmp_path: Path, line: str) -> None:
        assert ClaimCheck(self._root(tmp_path, line)).claims(None) == ["docs/guide.md:3"]

    @pytest.mark.parametrize(
        "line",
        [
            "Harness-Scaffold beats BMAD on approval gates.",
            "Harness-Scaffold beats OpenSpec on APPROVAL-GATES.",
        ],
    )
    def test_a_claim_the_result_shows_is_not_reported(self, tmp_path: Path, line: str) -> None:
        claims = ClaimCheck(self._root(tmp_path, line)).claims(self._matrix("harness-scaffold"))
        assert claims == []

    @pytest.mark.parametrize("winner", [None, "bmad"])
    def test_a_claim_on_a_criterion_not_won_is_reported(self, tmp_path: Path, winner: Optional[str]) -> None:
        root = self._root(tmp_path, "Harness-Scaffold beats BMAD on approval gates.")
        assert ClaimCheck(root).claims(self._matrix(winner)) == ["docs/guide.md:3"]

    def test_a_claim_naming_no_criterion_is_reported_even_with_a_result(self, tmp_path: Path) -> None:
        root = self._root(tmp_path, "Harness-Scaffold beats BMAD everywhere.")
        assert ClaimCheck(root).claims(self._matrix("harness-scaffold")) == ["docs/guide.md:3"]

    def test_claims_are_sorted_by_page(self, tmp_path: Path) -> None:
        root = self._root(tmp_path, "Harness-Scaffold beats BMAD.")
        self._page(root, "README.md", "Harness-Scaffold beats OpenSpec.\n")
        assert ClaimCheck(root).claims(None) == ["README.md:1", "docs/guide.md:3"]

    @pytest.mark.parametrize(
        "line",
        [
            "Harness-Scaffold beats every other tool on approval gates.",
            "Harness-Scaffold is compared with BMAD and OpenSpec.",
            "Harness-Scaffold is better than before.\nBMAD is another tool.",
        ],
    )
    def test_a_line_without_both_a_claim_and_a_contender_is_no_claim(self, tmp_path: Path, line: str) -> None:
        assert ClaimCheck(self._root(tmp_path, line)).claims(None) == []

    @pytest.mark.parametrize("folder", ClaimCheck.EXCLUDED)
    def test_the_specifications_and_the_tickets_are_left_out(self, tmp_path: Path, folder: str) -> None:
        root = self._root(tmp_path, "Nothing is claimed.")
        for name in ("README.md", "page.md"):
            self._page(root, f"{folder}{name}", "Harness-Scaffold beats BMAD.\n")
        check = ClaimCheck(root)
        assert check.claims(None) == []
        assert not [page for page in check.pages() if page.relative_to(root).as_posix().startswith(folder)]

    @pytest.mark.parametrize("folder", ClaimCheck.SKIPPED)
    def test_a_skipped_folder_holds_no_page(self, tmp_path: Path, folder: str) -> None:
        root = self._root(tmp_path, "Nothing is claimed.")
        self._page(root, f"{folder}/README.md", "Harness-Scaffold beats BMAD.\n")
        self._page(root, f"docs/{folder}/page.md", "Harness-Scaffold beats BMAD.\n")
        assert ClaimCheck(root).claims(None) == []

    def test_the_pages_are_the_readmes_and_the_documents_sorted_and_once_each(self, tmp_path: Path) -> None:
        root = self._root(tmp_path, "Nothing is claimed.")
        self._page(root, "docs/README.md", "# Documentation\n")
        self._page(root, "src/README.md", "# Source\n")
        self._page(root, "src/notes.md", "# Notes\n")
        pages = ClaimCheck(root).pages()
        assert pages == sorted(pages)
        assert [page.relative_to(root).as_posix() for page in pages] == [
            "README.md",
            "docs/README.md",
            "docs/guide.md",
            "src/README.md",
        ]

    def test_the_changelog_at_the_root_is_a_page(self, tmp_path: Path) -> None:
        root = self._root(tmp_path, "Nothing is claimed.")
        check = ClaimCheck(root)
        assert root / "CHANGELOG.md" not in check.pages()
        changelog = self._page(root, "CHANGELOG.md", "# Changelog\n")
        assert changelog in check.pages()

    def test_a_claim_in_the_changelog_is_reported(self, tmp_path: Path) -> None:
        root = self._root(tmp_path, "Nothing is claimed.")
        self._page(root, "CHANGELOG.md", "# Changelog\n\nHarness-Scaffold beats BMAD.\n")
        assert ClaimCheck(root).claims(None) == ["CHANGELOG.md:3"]

    def test_no_page_of_the_repository_claims_to_beat_a_contender(self) -> None:
        root = Path(__file__).resolve().parents[4]
        assert ClaimCheck(root).claims(None) == []
