from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.icon.icon import PageIconCheck


class TestIcon:
    PAGE = "docs/specs/page.md"

    def _check(self) -> PageIconCheck:
        return PageIconCheck(icons=DocumentIcons())

    def _missing(self, subject: str, file: str, line: int) -> RuleFinding:
        return RuleFinding(kind=FindingKind.ICON_MISSING, subject=subject, file=file, line=line)

    def test_a_page_whose_headings_all_carry_an_icon_gives_no_finding(self) -> None:
        text = "# 📏 Title\n\nWords.\n\n## 📑 Summary\n\n### ✅ Done\n\n###### ❌ Deep\n"

        assert self._check().findings(text, self.PAGE) == []

    @pytest.mark.parametrize("level", [1, 2, 3, 4, 5, 6])
    def test_a_bare_heading_is_reported_with_its_words_file_and_line(self, level: int) -> None:
        heading = f"{'#' * level} Summary of it"
        text = f"# 📏 Title\n\n{heading}\n"

        assert self._check().findings(text, self.PAGE) == [self._missing(heading, self.PAGE, 3)]

    def test_every_bare_heading_is_reported_in_line_order(self) -> None:
        text = "# First\n## 📑 Second\n## Third\n"

        assert self._check().findings(text, self.PAGE) == [
            self._missing("# First", self.PAGE, 1),
            self._missing("## Third", self.PAGE, 3),
        ]

    @pytest.mark.parametrize("line", ["#hashtag", "####### Seven marks", "Text # not a heading"])
    def test_a_line_that_is_no_heading_is_ignored(self, line: str) -> None:
        assert self._check().findings(f"{line}\n", self.PAGE) == []

    @pytest.mark.parametrize(("opening", "closing"), [("```bash", "```"), ("~~~", "~~~"), ("  ```", "  ```")])
    def test_a_heading_inside_a_fence_is_ignored_and_one_after_it_is_reported(self, opening: str, closing: str) -> None:
        text = f"# 📏 Title\n{opening}\n# a comment\n{closing}\n## After\n"

        assert self._check().findings(text, self.PAGE) == [self._missing("## After", self.PAGE, 5)]

    @pytest.mark.parametrize(
        "line",
        ['### <a id="x"></a>✅ Done', '## <a name="done"></a>📑 Summary', '## 📑 <a id="x"></a>Summary'],
    )
    def test_a_heading_whose_icon_follows_an_html_anchor_passes(self, line: str) -> None:
        assert self._check().findings(f"{line}\n", self.PAGE) == []

    def test_a_heading_with_an_anchor_and_no_icon_is_reported(self) -> None:
        text = '### <a id="x"></a>Done\n'

        assert self._check().findings(text, self.PAGE) == [self._missing("### Done", self.PAGE, 1)]

    @pytest.mark.parametrize(
        ("line", "subject"),
        [("## 🦄 Unicorn", "## Unicorn"), ("## ✅Done", "## ✅Done")],
    )
    def test_a_heading_without_a_listed_icon_and_a_space_is_reported(self, line: str, subject: str) -> None:
        assert self._check().findings(f"{line}\n", self.PAGE) == [self._missing(subject, self.PAGE, 1)]

    def test_inspect_reads_every_page_below_the_folder_sorted_by_path_and_changes_no_byte(self, tmp_path: Path) -> None:
        pages = {
            "docs/b.md": "# 📏 Fine\n".encode(),
            "docs/a/z.md": b"\xef\xbb\xbf# Deep\r\n",
            "docs/a-b.md": "# 📏 Fine\n\n## Bare\n".encode(),
            "docs/notes.txt": b"# Not a page\n",
            "other/c.md": b"# Outside\n",
        }
        for relative, content in pages.items():
            (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / relative).write_bytes(content)

        findings: List[RuleFinding] = self._check().inspect(tmp_path, "docs")

        assert findings == [
            self._missing("## Bare", "docs/a-b.md", 3),
            self._missing("# Deep", "docs/a/z.md", 1),
        ]
        assert {relative: (tmp_path / relative).read_bytes() for relative in pages} == pages

    def test_inspect_gives_paths_from_the_root_for_a_nested_folder(self, tmp_path: Path) -> None:
        (tmp_path / "docs" / "specs").mkdir(parents=True)
        (tmp_path / "docs" / "specs" / "page.md").write_text("# Bare\n", encoding="utf-8")

        findings = self._check().inspect(tmp_path, "docs/specs")

        assert findings == [self._missing("# Bare", "docs/specs/page.md", 1)]

    def test_inspect_of_a_missing_folder_gives_no_finding(self, tmp_path: Path) -> None:
        assert self._check().inspect(tmp_path, "docs") == []

    def test_inspect_does_not_catch_a_page_that_cannot_be_read(self, tmp_path: Path) -> None:
        (tmp_path / "docs").mkdir()
        (tmp_path / "docs" / "page.md").write_bytes(b"\xff\xfe\xff")

        with pytest.raises(SETextFileUnreadable):
            self._check().inspect(tmp_path, "docs")
