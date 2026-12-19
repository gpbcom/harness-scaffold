from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Optional


class TechnicalPage:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    REPOSITORY_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/"
    LINK: ClassVar[re.Pattern[str]] = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    CODE: ClassVar[re.Pattern[str]] = re.compile(r"`([^`\n]+)`")

    def __init__(self, path: Path) -> None:
        self.path = path
        self.lines = path.read_text(encoding="utf-8").splitlines()

    def _outside(self) -> List[str]:
        kept: List[str] = []
        fenced = False
        for line in self.lines:
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if not fenced:
                kept.append(line)
        return kept

    def _cells(self, line: str) -> List[str]:
        return [cell.strip().replace("`", "").strip() for cell in line.strip().strip("|").split("|")]

    def title(self) -> str:
        first = self.lines[0] if self.lines else ""
        assert first.startswith("# "), f"{self.path.name}: the first line is no '# ' title: {first!r}"
        return first[2:]

    def headings(self) -> List[str]:
        return [line[3:] for line in self._outside() if line.startswith("## ")]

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
        assert found, f"{self.path.name}: no section '## {heading}'"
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

    def table(self, heading: str) -> List[Dict[str, str]]:
        lines = [line for line in self.section(heading).splitlines()]
        rows: List[Dict[str, str]] = []
        start = next((i for i, line in enumerate(lines) if line.lstrip().startswith("|")), None)
        if start is None or start + 1 >= len(lines):
            return rows
        header = self._cells(lines[start])
        for line in lines[start + 2 :]:
            if not line.lstrip().startswith("|"):
                break
            rows.append(dict(zip(header, self._cells(line), strict=False)))
        return rows

    def links(self) -> List[str]:
        return [target for line in self._outside() for target in self.LINK.findall(line)]

    def code_names(self) -> List[str]:
        return [name for line in self._outside() for name in self.CODE.findall(line)]

    def missing_targets(self) -> List[str]:
        missing: List[str] = []
        for target in self.links():
            if target.startswith("#") or target.startswith("mailto:"):
                continue
            if target.startswith(self.REPOSITORY_URL):
                rest = target[len(self.REPOSITORY_URL) :]
                for prefix in ("blob/develop/", "tree/develop/"):
                    if rest.startswith(prefix):
                        resolved = self.ROOT / rest[len(prefix) :].split("#")[0]
                        if not resolved.exists():
                            missing.append(target)
                        break
                continue
            if re.match(r"https?://", target):
                continue
            resolved = self.path.parent / target.split("#")[0]
            if not resolved.exists():
                missing.append(target)
        return missing
