from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, List, Tuple

import pytest


class TestReadmeDocumentation:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    README: ClassVar[Path] = ROOT / "README.md"
    SITE: ClassVar[str] = "https://gpbcom.github.io/harness-scaffold/"
    RELEASES: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/releases/"
    MARK: ClassVar[str] = "coming with the 1.0.0 release"
    LINKS: ClassVar[Tuple[str, ...]] = ("docs/manual/index.md", "docs/benchmark/index.md", "docs/demo/index.md")
    ADDRESSES: ClassVar[Tuple[str, ...]] = (
        f"{SITE}manual/",
        f"{SITE}benchmark/",
        f"{SITE}demo/",
        f"{RELEASES}latest/download/hscaffold-demo.mp4",
        SITE,
    )

    def _parts(self) -> Tuple[List[str], List[str]]:
        header: List[str] = []
        documentation: List[str] = []
        current = header
        fenced = False
        for line in self.README.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced and line.startswith("## "):
                current = documentation if line.rstrip().endswith("Documentation") else []
            current.append(line)
        assert documentation, "No section named Documentation."
        return header, documentation

    def _blocks(self, lines: List[str]) -> List[str]:
        """Give each paragraph or list item on one line."""
        blocks: List[List[str]] = [[]]
        for line in lines:
            if not line.strip() or re.match(r"\s*[-*+] ", line):
                blocks.append([])
            blocks[-1].append(line)
        return [" ".join(" ".join(block).split()) for block in blocks if block]

    def _published(self, block: str) -> List[str]:
        targets = re.findall(r'\]\(([^)\s]+)|href="([^"]+)"', block)
        return [
            markdown or html for markdown, html in targets if (markdown or html).startswith((self.SITE, self.RELEASES))
        ]

    def _addresses(self, block: str) -> List[str]:
        return [code for code in re.findall(r"`([^`\s]+)`", block) if code.startswith((self.SITE, self.RELEASES))]

    @pytest.mark.parametrize("target", LINKS)
    def test_the_documentation_section_links_the_markdown_of_the_repository(self, target: str) -> None:
        section = "\n".join(self._parts()[1])
        assert target in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", section)

    @pytest.mark.parametrize("address", ADDRESSES)
    def test_the_documentation_section_writes_the_address_of_the_site_or_the_release_as_text(
        self, address: str
    ) -> None:
        blocks = self._blocks(self._parts()[1])
        assert [block for block in blocks if address in self._addresses(block)] != []

    def test_the_documentation_section_links_no_page_of_the_site_or_a_release_before_the_release(self) -> None:
        assert [link for block in self._blocks(self._parts()[1]) for link in self._published(block)] == []

    def test_the_header_links_no_page_of_the_site_or_a_release_before_the_release(self) -> None:
        assert [link for block in self._blocks(self._parts()[0]) for link in self._published(block)] == []

    def test_each_address_of_the_site_or_a_release_of_the_documentation_section_is_marked_as_coming(self) -> None:
        blocks = [block for block in self._blocks(self._parts()[1]) if self._addresses(block)]
        assert blocks
        assert [block for block in blocks if self.MARK not in block] == []
