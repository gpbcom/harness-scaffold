from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, List


class TestReadmeNextStep:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    README: ClassVar[Path] = ROOT / "README.md"
    CHAPTER: ClassVar[str] = "docs/manual/f01-project-setup.md"

    def _first_run(self) -> List[str]:
        found: List[str] = []
        fenced = False
        inside = False
        for line in self.README.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced and re.match(r"#{1,3} ", line):
                inside = line.startswith("### ") and line.rstrip().endswith("First run")
                continue
            if inside:
                found.append(line)
        assert found, "No subsection named First run."
        return found

    def test_the_first_run_ends_with_the_next_step_in_the_user_manual(self) -> None:
        paragraphs = re.split(r"\n\s*\n", "\n".join(self._first_run()).strip())
        assert self.CHAPTER in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", paragraphs[-1])
