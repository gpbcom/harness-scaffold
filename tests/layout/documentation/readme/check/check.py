from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Set, Tuple

# First-party imports
from tests.layout.documentation.readme.mermaid.mermaid import MermaidBlock


class ReadmeCheck:
    SECTIONS: ClassVar[List[str]] = [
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
    CENTRED: ClassVar[str] = '<div align="center">'
    FENCE: ClassVar[re.Pattern[str]] = re.compile(r"\s*(?:(`{3,})([^`]*)|(~{3,})(.*))")
    PREFIX: ClassVar[re.Pattern[str]] = re.compile(r"^[\W\d_]+")
    LOGO: ClassVar[re.Pattern[str]] = re.compile(r'<img\b[^>]*?\ssrc="assets/')
    BADGE: ClassVar[re.Pattern[str]] = re.compile(r"https://(?:img\.shields\.io/|github\.com/[^/]+/[^/]+/actions/)")
    TARGET: ClassVar[re.Pattern[str]] = re.compile(r'\]\(\s*([^)\s]+)|\b(?:src|href)="([^"]*)"')
    EXTERNAL: ClassVar[Tuple[str, ...]] = ("http://", "https://", "mailto:")
    HEADING: ClassVar[re.Pattern[str]] = re.compile(r" {0,3}#{1,6}\s+(.*?)(?:\s+#+)?\s*")
    DESTINATION: ClassVar[re.Pattern[str]] = re.compile(r"\]\([^)]*\)")
    ATTRIBUTE: ClassVar[re.Pattern[str]] = re.compile(r'(?<![\w-])(?:id|name)="([^"]+)"')

    def __init__(self, path: Path) -> None:
        self.path = path

    def _lines(self, path: Path) -> List[str]:
        return path.read_text(encoding="utf-8").splitlines()

    def _scan(self, path: Path) -> Tuple[List[Tuple[int, str]], List[Tuple[int, str, List[str]]]]:
        outside: List[Tuple[int, str]] = []
        fences: List[Tuple[int, str, List[str]]] = []
        opening = ""
        for number, line in enumerate(self._lines(path), start=1):
            match = self.FENCE.fullmatch(line)
            marker = (match.group(1) or match.group(3)) if match else ""
            info = (match.group(2) or match.group(4) or "").strip() if match else ""
            if not opening and marker:
                opening = marker
                words = info.split()
                fences.append((number, words[0] if words else "", []))
            elif not opening:
                outside.append((number, line))
            elif marker.startswith(opening) and not info:
                opening = ""
            else:
                fences[-1][2].append(line)
        return outside, fences

    def _name(self, heading: str) -> str:
        return self.PREFIX.sub("", heading).strip()

    def _headings(self, outside: List[Tuple[int, str]]) -> List[Tuple[int, str]]:
        return [(number, self._name(line[3:])) for number, line in outside if line.startswith("## ")]

    def _within(self, headings: List[Tuple[int, str]], number: int) -> str:
        before = [name for line, name in headings if line < number]
        return before[-1] if before else ""

    def _header_gaps(self, outside: List[Tuple[int, str]]) -> List[str]:
        headings = self._headings(outside)
        end = headings[0][0] if headings else None
        header = [line for number, line in outside if end is None or number < end]
        text = "\n".join(header)
        targets = [first or second for first, second in self.TARGET.findall(text)]
        found: List[str] = []
        if all(line.strip() != self.CENTRED for line in header):
            found.append("Header: no centred block.")
        if not self.LOGO.search(text):
            found.append("Header: no logo.")
        if sum(line.startswith("# ") for line in header) != 1:
            found.append("Header: no title.")
        if not any(self.BADGE.match(target) for target in targets):
            found.append("Header: no badge.")
        if all(line.rstrip() != "> [!NOTE]" for line in header):
            found.append("Header: no status note.")
        return found

    def _order_gaps(self, names: List[str], expected: List[str], missing: str, disordered: str) -> List[str]:
        found = [f"{missing}: {name}." for name in expected if name not in names]
        highest = -1
        for name in names:
            if name not in expected:
                continue
            position = expected.index(name)
            if position < highest:
                found.append(f"{disordered}: {name}.")
            highest = max(highest, position)
        return found

    def _section_gaps(self, names: List[str]) -> List[str]:
        ordered = self._order_gaps(names, self.SECTIONS, "Missing section", "Section out of order")
        missing = [gap for gap in ordered if gap.startswith("Missing")]
        unexpected = [f"Unexpected section: {name}." for name in names if name not in self.SECTIONS]
        return missing + unexpected + ordered[len(missing) :]

    def _step_gaps(self, outside: List[Tuple[int, str]]) -> List[str]:
        headings = self._headings(outside)
        if all(name != "Quick start" for _, name in headings):
            return []
        steps = [
            self._name(line[4:])
            for number, line in outside
            if line.startswith("### ") and self._within(headings, number) == "Quick start"
        ]
        return self._order_gaps(steps, self.QUICK_START, "Missing Quick start step", "Quick start step out of order")

    def _diagram_gaps(self, outside: List[Tuple[int, str]], blocks: List[MermaidBlock]) -> List[str]:
        headings = self._headings(outside)
        if all(name != "Architecture" for _, name in headings):
            return []
        if any(self._within(headings, block.line) == "Architecture" for block in blocks):
            return []
        return ["Architecture: no Mermaid diagram."]

    def _footer_gaps(self, outside: List[Tuple[int, str]]) -> List[str]:
        written = [line.strip() for line in self._lines(self.path) if line.strip()]
        licence = [number for number, name in self._headings(outside) if name == "Licence"]
        centred = licence and any(number > licence[0] and line.strip() == self.CENTRED for number, line in outside)
        if written and written[-1] == "</div>" and centred:
            return []
        return ["Footer: no centred block closing the file."]

    def _anchors(self, path: Path) -> Set[str]:
        anchors: Set[str] = set()
        for _, line in self._scan(path)[0]:
            anchors.update(self.ATTRIBUTE.findall(line))
            heading = self.HEADING.fullmatch(line)
            if not heading:
                continue
            text = self.DESTINATION.sub("]", heading.group(1)).lower()
            slug = "".join(character for character in text if character.isalnum() or character in " -_")
            slug = slug.replace(" ", "-")
            unique = slug
            repeat = 0
            while unique in anchors:
                repeat += 1
                unique = f"{slug}-{repeat}"
            anchors.add(unique)
        return anchors

    def _broken(self, target: str) -> bool:
        part, _, anchor = target.partition("#")
        linked = self.path.parent / part if part else self.path
        if not linked.exists():
            return True
        if not anchor or (part and not part.endswith(".md")):
            return False
        return anchor not in self._anchors(linked)

    def _link_gaps(self, outside: List[Tuple[int, str]]) -> List[str]:
        return [
            f"Broken link at line {number}: {target}."
            for number, line in outside
            for target in (first or second for first, second in self.TARGET.findall(line))
            if not target.startswith(self.EXTERNAL) and self._broken(target)
        ]

    def sections(self) -> List[str]:
        return [name for _, name in self._headings(self._scan(self.path)[0])]

    def blocks(self) -> List[MermaidBlock]:
        return [MermaidBlock(lines, number) for number, kind, lines in self._scan(self.path)[1] if kind == "mermaid"]

    def gaps(self) -> List[str]:
        outside = self._scan(self.path)[0]
        blocks = self.blocks()
        return [
            *self._header_gaps(outside),
            *self._section_gaps(self.sections()),
            *self._step_gaps(outside),
            *self._diagram_gaps(outside, blocks),
            *self._footer_gaps(outside),
            *self._link_gaps(outside),
            *(problem for block in blocks for problem in block.problems()),
        ]
