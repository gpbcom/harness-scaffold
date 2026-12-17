from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.spec.exception import SESpecPageUnreadable
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog
from hscaffold.module.spec.tree.tree import SpecTree


class TestTree:
    def _write(self, folder: Path, relative: str, text: str = "# T\n") -> Path:
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _id_of(self, folder: Path, name: str) -> Optional[str]:
        tree = SpecTree(folder)
        return tree.id_of(tree.add(self._write(folder, name)))

    def _found(self, text: str) -> List[str]:
        pattern = SpecTree(Path("/nowhere")).citation_pattern()
        return [match.group(0) for match in re.finditer(pattern, text)]

    def test_a_new_tree_has_no_document_and_the_catalogue_kinds_then_the_persona_kind(self, tmp_path: Path) -> None:
        tree = SpecTree(tmp_path)
        catalogue = SpecKindCatalog().kinds()
        assert tree.folder == tmp_path
        assert tree.documents == []
        assert [kind.code for kind in tree.kinds[: len(catalogue)]] == [kind.code for kind in catalogue]
        extra = tree.kinds[len(catalogue) :]
        assert [kind.code for kind in extra] == ["u"]
        assert extra[0].prefix == "U"

    def test_given_kinds_replace_the_default_ones(self, tmp_path: Path) -> None:
        kinds: List[SpecKind] = SpecKindCatalog().kinds()[:2]
        assert SpecTree(tmp_path, kinds).kinds == kinds

    def test_the_paths_are_sorted_and_leave_out_templates_ids_hidden_folders_and_other_files(
        self, tmp_path: Path
    ) -> None:
        for relative in [
            "b/page.md",
            "a/z.md",
            "a/a.md",
            "README.md",
            "_templates/uc.md",
            "ids.md",
            "sub/ids.md",
            ".hidden/x.md",
            "a/.cache/y.md",
            "a/notes.txt",
            "a/image.png",
        ]:
            self._write(tmp_path, relative)
        found = [path.relative_to(tmp_path).as_posix() for path in SpecTree(tmp_path).paths()]
        assert found == ["README.md", "a/a.md", "a/z.md", "b/page.md"]

    def test_add_reads_the_file_and_keeps_it_among_the_documents(self, tmp_path: Path) -> None:
        path = self._write(tmp_path, "02-functional/uc-f4-01-x.md", "# Héllo\n")
        tree = SpecTree(tmp_path)
        document = tree.add(path)
        assert tree.documents == [document]
        assert document.relative == "02-functional/uc-f4-01-x.md"
        assert document.path == path
        assert document.title() == "Héllo"

    def test_a_file_that_is_not_utf_8_is_refused_with_the_usage_exit_code(self, tmp_path: Path) -> None:
        path = tmp_path / "bad.md"
        path.write_bytes(b"# T\n\xff\xfe broken\n")
        with pytest.raises(SESpecPageUnreadable) as raised:
            SpecTree(tmp_path).add(path)
        assert raised.value.exit_code == ExitCode.USAGE

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecPageUnreadable):
            SpecTree(tmp_path).add(tmp_path / "absent.md")

    def test_pages_and_readmes_split_the_documents(self, tmp_path: Path) -> None:
        tree = SpecTree(tmp_path)
        readme = tree.add(self._write(tmp_path, "README.md"))
        page = tree.add(self._write(tmp_path, "uc-f4-01-x.md"))
        sub = tree.add(self._write(tmp_path, "a/README.md"))
        assert tree.pages() == [page]
        assert tree.readmes() == [readme, sub]

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("uc-f4-03-check.md", "UC-F4-03"),
            ("req-t01-03-x.md", "REQ-T01-03"),
            ("br-f4-01-one-page.md", "BR-F4-01"),
            ("d29-decision.md", "D29"),
            ("q1-question.md", "Q1"),
            ("u02-persona.md", "U02"),
            ("xx-f1-02-unknown.md", "XX-F1-02"),
            ("notes.md", None),
            ("uc12-owned-kind-without-owner-form.md", None),
            ("zz9-unknown-ownerless.md", None),
            ("README.md", None),
        ],
    )
    def test_the_id_is_the_one_that_starts_the_file_name(
        self, tmp_path: Path, name: str, expected: Optional[str]
    ) -> None:
        assert self._id_of(tmp_path, name) == expected

    @pytest.mark.parametrize(
        ("name", "code"),
        [
            ("uc-f4-03-x.md", "uc"),
            ("req-t01-03-x.md", "req"),
            ("e-f4-01-x.md", "e"),
            ("d29-x.md", "d"),
            ("q1-x.md", "q"),
            ("u02-x.md", "u"),
            ("xx-f1-02-x.md", None),
            ("notes.md", None),
        ],
    )
    def test_the_kind_is_the_one_of_the_id_and_none_without_a_known_kind(
        self, tmp_path: Path, name: str, code: Optional[str]
    ) -> None:
        tree = SpecTree(tmp_path)
        kind = tree.kind_of(tree.add(self._write(tmp_path, name)))
        assert (kind.code if kind else None) == code

    def test_the_holders_of_an_id_are_every_page_that_carries_it(self, tmp_path: Path) -> None:
        tree = SpecTree(tmp_path)
        first = tree.add(self._write(tmp_path, "a/d29-one.md"))
        second = tree.add(self._write(tmp_path, "b/d29-two.md"))
        tree.add(self._write(tmp_path, "c/d30-other.md"))
        assert tree.holders("D29") == [first, second]
        assert tree.holders("D99") == []

    def test_the_document_of_a_path_is_found_once_resolved(self, tmp_path: Path) -> None:
        tree = SpecTree(tmp_path)
        path = self._write(tmp_path, "a/page.md")
        document = tree.add(path)
        assert tree.document(tmp_path / "a" / ".." / "a" / "page.md") is document
        assert tree.document(tmp_path / "a" / "other.md") is None

    @pytest.mark.parametrize("text", ["UC-F4-03", "REQ-T01-03", "D29", "Q1", "U02", "BR-F10-123", "E-F4-01"])
    def test_the_citation_pattern_finds_an_id(self, text: str) -> None:
        assert self._found(f"See {text} now.") == [text]

    @pytest.mark.parametrize(
        "text",
        ["T3.07", "S10", "E3.2", "U2", "Q1.2", "uc-f4-03", "XUC-F4-03", "UC-F4-03-x", "UC-F4-3", "UC-F4-03_x", "D2x"],
    )
    def test_the_citation_pattern_leaves_out_what_is_no_id(self, text: str) -> None:
        assert self._found(f"See {text} now.") == []

    def test_an_id_closing_a_sentence_is_still_found(self) -> None:
        assert self._found("It is D29. Next Q1, and (UC-F4-03).") == ["D29", "Q1", "UC-F4-03"]
