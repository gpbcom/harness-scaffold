from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, List, Tuple
from urllib.parse import unquote

from tests.e2e.benchmark.claim.claim import ClaimCheck
from tests.layout.documentation.readme.check.check import ReadmeCheck


class TestReadmePromotionProse:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    README: ClassVar[Path] = ROOT / "README.md"
    EXTERNAL: ClassVar[Tuple[str, ...]] = ("http://", "https://", "mailto:", "#")

    def _linking_parts(self) -> List[str]:
        """Give the lines of the header, the Documentation section and the First run subsection."""
        found: List[str] = []
        fenced = False
        section = ""
        step = ""
        for line in self.README.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced and line.startswith("## "):
                section, step = line.rstrip(), ""
            elif not fenced and line.startswith("### "):
                step = line.rstrip()
            if not section or section.endswith("Documentation") or step.endswith("First run"):
                found.append(line)
        return found

    def test_the_readme_check_finds_no_gap(self) -> None:
        assert ReadmeCheck(self.README).gaps() == []

    def test_each_relative_link_of_the_header_the_documentation_and_the_first_run_resolves(self) -> None:
        text = "\n".join(self._linking_parts())
        found = re.findall(r'\]\(\s*([^)\s]+)|\b(?:src|href)="([^"]*)"', text)
        targets = [first or second for first, second in found]
        relative = [target for target in targets if not target.startswith(self.EXTERNAL)]
        assert relative
        assert [target for target in relative if not (self.ROOT / unquote(target.partition("#")[0])).is_file()] == []

    def test_the_readme_makes_no_claim_of_beating_a_contender(self) -> None:
        claims = ClaimCheck(self.ROOT).claims(None)
        assert [claim for claim in claims if claim.startswith("README.md:")] == []

    def test_the_readme_holds_no_em_dash(self) -> None:
        assert chr(0x2014) not in self.README.read_text(encoding="utf-8")
