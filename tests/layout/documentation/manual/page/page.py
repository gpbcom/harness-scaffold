from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Optional


class ManualPage:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / "docs" / "manual"
    REPOSITORY_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/blob/develop/"
    SPECS_PREFIX: ClassVar[str] = "docs/specs/"
    LINK: ClassVar[re.Pattern[str]] = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

    def __init__(self, path: Path) -> None:
        self.path = path
        self.name = path.name
        self.lines: List[str] = path.read_text(encoding="utf-8").splitlines()

    def title(self) -> str:
        first = self.lines[0] if self.lines else ""
        assert first.startswith("# "), f"{self.name}: the first line is no '# ' title: {first!r}"
        return first[2:]

    def text(self) -> str:
        return "\n".join(self.lines)

    def prose(self) -> List[str]:
        kept: List[str] = []
        fenced = False
        for line in self.lines:
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if not fenced:
                kept.append(line)
        return kept

    def headings(self) -> List[str]:
        return [line[3:] for line in self.prose() if line.startswith("## ")]

    def section(self, heading: str) -> str:
        collected: List[str] = []
        found = False
        fenced = False
        for line in self.lines:
            is_fence = line.lstrip().startswith("```")
            if not fenced and line.startswith("## "):
                if found:
                    break
                found = line[3:] == heading
            if found:
                collected.append(line)
            if is_fence:
                fenced = not fenced
        assert found, f"{self.name}: no section '## {heading}'"
        return "\n".join(collected)

    def blocks(self, language: str, heading: Optional[str] = None) -> List[str]:
        lines = self.section(heading).splitlines() if heading is not None else self.lines
        found: List[str] = []
        current: Optional[List[str]] = None
        wanted = False
        for line in lines:
            if line.lstrip().startswith("```"):
                if current is None:
                    info = line.lstrip()[3:].split()
                    wanted = bool(info) and info[0] == language
                    current = []
                else:
                    if wanted:
                        found.append("\n".join(current))
                    current = None
                continue
            if current is not None:
                current.append(line)
        return found

    def links(self) -> List[str]:
        return [target for line in self.prose() for target in self.LINK.findall(line)]

    def spec_paths(self) -> List[str]:
        prefix = self.REPOSITORY_URL + self.SPECS_PREFIX
        return [
            target[len(self.REPOSITORY_URL) :].split("#")[0] for target in self.links() if target.startswith(prefix)
        ]

    def missing_targets(self) -> List[str]:
        missing: List[str] = []
        for target in self.links():
            if target.startswith(self.REPOSITORY_URL + self.SPECS_PREFIX):
                resolved = self.ROOT / target[len(self.REPOSITORY_URL) :].split("#")[0]
            elif target.startswith("#") or re.match(r"[a-z][a-z0-9+.-]*:", target):
                continue
            else:
                resolved = self.path.parent / target.split("#")[0]
            if not resolved.exists():
                missing.append(target)
        return missing

    @staticmethod
    def every() -> List[ManualPage]:
        return [ManualPage(path) for path in sorted(ManualPage.FOLDER.glob("*.md")) if path.name != "README.md"]
