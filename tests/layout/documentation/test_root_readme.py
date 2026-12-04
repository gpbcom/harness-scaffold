from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, List, Tuple

import pytest


class TestRootReadme:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]
    README: ClassVar[Path] = ROOT / "README.md"
    HEADINGS: ClassVar[List[str]] = [
        "Table of contents",
        "Overview",
        "Key features",
        "Architecture",
        "Quick start",
        "Roadmap",
        "How it is built",
        "Project structure",
        "Testing and quality",
        "Documentation",
        "Contributing",
        "Security",
        "Licence",
    ]
    QUICK_START: ClassVar[List[str]] = ["Prerequisites", "Install", "First run"]
    BADGE_PREFIXES: ClassVar[Tuple[str, ...]] = (
        "https://img.shields.io/",
        "https://github.com/gpbcom/harness-scaffold/actions/",
    )

    def _lines(self) -> List[str]:
        return self.README.read_text(encoding="utf-8").splitlines()

    def _outside_fences(self) -> List[Tuple[int, str]]:
        kept: List[Tuple[int, str]] = []
        inside = False
        for number, line in enumerate(self._lines()):
            if line.lstrip().startswith("```"):
                inside = not inside
                continue
            if not inside:
                kept.append((number, line))
        return kept

    def _name(self, line: str, marker: str) -> str:
        text = line[len(marker) :]
        match = re.search(r"[A-Za-z]", text)
        return text[match.start() :].strip() if match else ""

    def _headings(self, marker: str) -> List[Tuple[int, str]]:
        return [(n, self._name(line, marker)) for n, line in self._outside_fences() if line.startswith(marker)]

    def _first_h2(self) -> int:
        headings = self._headings("## ")
        return headings[0][0] if headings else len(self._lines())

    def _section(self, name: str) -> Tuple[int, int]:
        h2 = self._headings("## ")
        for index, (number, title) in enumerate(h2):
            if title == name:
                end = h2[index + 1][0] if index + 1 < len(h2) else len(self._lines())
                return number, end
        raise AssertionError(f"No section named {name!r}.")

    def _header(self) -> List[str]:
        return [line for n, line in self._outside_fences() if n < self._first_h2()]

    def _targets(self) -> List[str]:
        found: List[str] = []
        for _, line in self._outside_fences():
            found += re.findall(r"\]\(([^)\s]+)", line)
            found += re.findall(r'(?:src|href)="([^"]+)"', line)
        relative = [t for t in found if not t.startswith(("http://", "https://", "mailto:", "#"))]
        return sorted(set(relative))

    def test_the_header_is_a_centred_block_with_logo_title_badge_and_close(self) -> None:
        header = self._header()
        stripped = [line.strip() for line in header]
        assert '<div align="center">' in stripped
        text = "\n".join(header)
        assert "<img" in text
        assert 'src="assets/logo.svg"' in text
        h1 = [line for line in header if line.startswith("# ")]
        assert len(h1) == 1
        assert "Harness-Scaffold" in h1[0]
        assert any(prefix in text for prefix in self.BADGE_PREFIXES)
        assert "</div>" in stripped
        assert stripped.index("</div>") > header.index(h1[0])

    def test_the_note_callout_comes_before_the_first_section(self) -> None:
        assert "> [!NOTE]" in [line.rstrip() for line in self._header()]

    def test_the_sections_are_exactly_the_expected_ones_in_order(self) -> None:
        assert [title for _, title in self._headings("## ")] == self.HEADINGS

    def test_the_quick_start_sub_headings_are_in_order(self) -> None:
        start, end = self._section("Quick start")
        names = [title for n, title in self._headings("### ") if start < n < end]
        assert [name for name in names if name in self.QUICK_START] == self.QUICK_START

    def test_the_architecture_section_holds_a_mermaid_fence(self) -> None:
        start, end = self._section("Architecture")
        assert "```mermaid" in [line.rstrip() for line in self._lines()[start:end]]

    def test_the_footer_is_a_centred_block_closing_the_file(self) -> None:
        start, _ = self._section("Licence")
        lines = self._lines()
        assert '<div align="center">' in [line.strip() for line in lines[start:]]
        assert [line for line in lines if line.strip()][-1].strip() == "</div>"

    def test_every_relative_link_resolves(self) -> None:
        missing = [t for t in self._targets() if not (self.ROOT / t.split("#", 1)[0]).exists()]
        assert missing == []

    def test_the_readme_holds_no_em_dash(self) -> None:
        assert chr(0x2014) not in self.README.read_text(encoding="utf-8")

    @pytest.mark.parametrize("target", ["assets/logo.svg"])
    def test_the_logo_placeholder_exists(self, target: str) -> None:
        assert (self.ROOT / target).is_file()
