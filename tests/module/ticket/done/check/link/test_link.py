from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.module.ticket.done.check.link.link import DocumentLinkCheck


class TestDocumentLinkCheck:
    def _project(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        (root / "docs" / "tickets" / "T1.01").mkdir(parents=True)
        (root / "src").mkdir()
        (root / "src" / "app.py").write_text("one = 1\ntwo = 2\nthree = 3\n", encoding="utf-8")
        (tmp_path / "outside.md").write_text("Outside.\n", encoding="utf-8")
        return root

    def _folder(self, root: Path) -> Path:
        return root / "docs" / "tickets" / "T1.01"

    def _document(self, root: Path, name: str, text: str) -> Path:
        document = self._folder(root) / name
        document.write_text(text, encoding="utf-8")
        return document

    def _failure(self, name: str, line: int, target: str) -> DoneFailure:
        return DoneFailure(file=f"docs/tickets/T1.01/{name}", line=line, message=f"The link {target} does not resolve.")

    def _broken(self, root: Path, text: str) -> List[DoneFailure]:
        return DocumentLinkCheck(root).broken(text, self._folder(root) / "REVIEW.md")

    def test_the_check_names_itself_and_its_three_documents_in_order(self) -> None:
        assert DocumentLinkCheck.NAME == "documents"
        assert DocumentLinkCheck.DOCUMENTS == ("REVIEW.md", "EXPLAIN.md", "IMPLEMENTATION.md")

    @pytest.mark.parametrize(
        "link",
        [
            "[app](../../../src/app.py)",
            "[sources](../../../src)",
            "[sources](../../../src/)",
            "[folder](.)",
            "[app](<../../../src/app.py>)",
            '[app](../../../src/app.py "The application")',
            "![app](../../../src/app.py)",
        ],
    )
    def test_a_relative_link_to_an_existing_file_or_folder_resolves(self, tmp_path: Path, link: str) -> None:
        root = self._project(tmp_path)

        assert self._broken(root, f"See {link}.\n") == []

    @pytest.mark.parametrize("target", ["missing.md", "../../../src/missing.py", "../../../missing/"])
    def test_a_link_to_a_missing_file_is_one_failure_at_its_line(self, tmp_path: Path, target: str) -> None:
        root = self._project(tmp_path)

        failures = self._broken(root, f"# Review\n\nSee [the file]({target}).\n")

        assert failures == [self._failure("REVIEW.md", 3, target)]

    def test_a_missing_image_is_a_failure(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)

        failures = self._broken(root, "![screen](missing.png)\n")

        assert failures == [self._failure("REVIEW.md", 1, "missing.png")]

    def test_every_broken_link_is_reported_in_order_of_appearance(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        text = "[z](z.md) and [app](../../../src/app.py) and [a](a.md)\n\n[m](m.md)\n"

        failures = self._broken(root, text)

        assert failures == [
            self._failure("REVIEW.md", 1, "z.md"),
            self._failure("REVIEW.md", 1, "a.md"),
            self._failure("REVIEW.md", 3, "m.md"),
        ]

    @pytest.mark.parametrize("fragment", ["#L1", "#L2", "#L3", "#L2-L3", "#section"])
    def test_a_fragment_within_the_file_resolves(self, tmp_path: Path, fragment: str) -> None:
        root = self._project(tmp_path)

        assert self._broken(root, f"[app](../../../src/app.py{fragment})\n") == []

    @pytest.mark.parametrize("fragment", ["#L4", "#L9", "#L2-L9"])
    def test_a_line_past_the_end_of_the_file_does_not_resolve(self, tmp_path: Path, fragment: str) -> None:
        root = self._project(tmp_path)
        target = f"../../../src/app.py{fragment}"

        failures = self._broken(root, f"[app]({target})\n")

        assert failures == [self._failure("REVIEW.md", 1, target)]

    @pytest.mark.parametrize(
        "target",
        [
            "http://example.invalid/missing.md",
            "https://example.invalid/missing.md#L9",
            "mailto:someone@example.invalid",
            "#a-section",
            "#L9",
        ],
    )
    def test_a_link_with_a_scheme_or_only_an_anchor_is_not_checked(self, tmp_path: Path, target: str) -> None:
        root = self._project(tmp_path)

        assert self._broken(root, f"[elsewhere]({target})\n") == []

    @pytest.mark.parametrize("target", ["../../../../outside.md", "../../../.."])
    def test_a_link_that_leaves_the_root_is_broken(self, tmp_path: Path, target: str) -> None:
        root = self._project(tmp_path)

        failures = self._broken(root, f"[outside]({target})\n")

        assert failures == [self._failure("REVIEW.md", 1, target)]

    def test_the_links_of_a_document_that_does_not_exist_yet_are_checked(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        document = self._folder(root) / "EXPLAIN.md"

        failures = DocumentLinkCheck(root).broken("[app](../../../src/app.py)\n[gone](gone.md)\n", document)

        assert failures == [self._failure("EXPLAIN.md", 2, "gone.md")]
        assert not document.exists()

    def test_a_folder_with_none_of_the_documents_has_no_verdict(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._document(root, "TICKET.md", "[gone](gone.md)\n")

        assert DocumentLinkCheck(root).verdict(self._folder(root)) is None

    @pytest.mark.parametrize(
        "names",
        [["REVIEW.md"], ["EXPLAIN.md"], ["IMPLEMENTATION.md"], ["REVIEW.md", "EXPLAIN.md", "IMPLEMENTATION.md"]],
    )
    def test_documents_whose_links_all_resolve_pass(self, tmp_path: Path, names: List[str]) -> None:
        root = self._project(tmp_path)
        for name in names:
            self._document(root, name, "[app](../../../src/app.py#L2)\n")

        verdict = DocumentLinkCheck(root).verdict(self._folder(root))

        assert verdict == DoneVerdict(name="documents", status=DoneStatus.PASSED, exit_code=0)

    def test_the_broken_links_of_every_existing_document_fail_in_the_order_of_the_documents(
        self, tmp_path: Path
    ) -> None:
        root = self._project(tmp_path)
        self._document(root, "IMPLEMENTATION.md", "[third](third.md)\n")
        self._document(root, "EXPLAIN.md", "Text.\n[second](second.md)\n")
        self._document(root, "REVIEW.md", "[first](first.md)\n")

        verdict = DocumentLinkCheck(root).verdict(self._folder(root))

        assert verdict == DoneVerdict(
            name="documents",
            status=DoneStatus.FAILED,
            exit_code=1,
            failures=[
                self._failure("REVIEW.md", 1, "first.md"),
                self._failure("EXPLAIN.md", 2, "second.md"),
                self._failure("IMPLEMENTATION.md", 1, "third.md"),
            ],
        )

    def test_a_document_that_is_not_utf_8_is_one_failure(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        (self._folder(root) / "REVIEW.md").write_bytes(b"\xff\xfe [gone](gone.md) \xe9\n")
        self._document(root, "EXPLAIN.md", "[second](second.md)\n")

        verdict = DocumentLinkCheck(root).verdict(self._folder(root))

        assert verdict is not None
        assert verdict.status is DoneStatus.FAILED
        assert verdict.exit_code == 1
        assert [failure.file for failure in verdict.failures] == [
            "docs/tickets/T1.01/REVIEW.md",
            "docs/tickets/T1.01/EXPLAIN.md",
        ]
