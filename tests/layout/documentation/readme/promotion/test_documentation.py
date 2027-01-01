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
    TARGETS: ClassVar[Tuple[str, ...]] = (
        "docs/manual/index.md",
        f"{SITE}manual/",
        "docs/benchmark/index.md",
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

    def _published(self, block: str) -> bool:
        targets = re.findall(r'\]\(([^)\s]+)|href="([^"]+)"', block)
        return any((markdown or html).startswith((self.SITE, self.RELEASES)) for markdown, html in targets)

    @pytest.mark.parametrize("target", TARGETS)
    def test_the_documentation_section_links_the_target(self, target: str) -> None:
        section = "\n".join(self._parts()[1])
        assert target in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", section)

    def test_each_link_to_the_site_or_a_release_of_the_documentation_section_is_marked_as_coming(self) -> None:
        blocks = [block for block in self._blocks(self._parts()[1]) if self._published(block)]
        assert blocks
        assert [block for block in blocks if self.MARK not in block] == []

    def test_each_link_to_the_site_or_a_release_of_the_header_is_marked_as_coming(self) -> None:
        blocks = [block for block in self._blocks(self._parts()[0]) if self._published(block)]
        assert blocks
        assert [block for block in blocks if self.MARK not in block] == []
