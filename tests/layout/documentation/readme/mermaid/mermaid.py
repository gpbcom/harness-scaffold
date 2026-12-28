from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Tuple


class MermaidBlock:
    DIAGRAMS: ClassVar[Tuple[str, ...]] = (
        "flowchart",
        "graph",
        "sequenceDiagram",
        "classDiagram",
        "stateDiagram",
        "stateDiagram-v2",
        "erDiagram",
        "gantt",
        "pie",
        "journey",
        "mindmap",
        "timeline",
        "gitGraph",
    )
    DIRECTIONS: ClassVar[Tuple[str, ...]] = ("TB", "TD", "BT", "LR", "RL")
    OPENERS: ClassVar[Tuple[str, ...]] = ("loop", "alt", "opt", "par", "critical", "break", "rect", "box")
    FLOWCHARTS: ClassVar[Tuple[str, ...]] = ("flowchart", "graph")
    BRANCHES: ClassVar[Tuple[Tuple[str, str], ...]] = (("else", "alt"), ("and", "par"))
    STATEMENTS: ClassVar[Tuple[str, ...]] = ("classDef ", "class ", "style ", "linkStyle ", "click ")
    PAIRS: ClassVar[Tuple[Tuple[str, str], ...]] = (("(", ")"), ("[", "]"), ("{", "}"))
    QUOTED: ClassVar[re.Pattern[str]] = re.compile(r'"[^"]*"')
    FLAG_ID: ClassVar[re.Pattern[str]] = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]*\Z")
    FLAG_REST: ClassVar[re.Pattern[str]] = re.compile(r">(?:(?!--|==|-\.)[^\[\]|])*\]")
    LABEL: ClassVar[str] = r"[^\[\](){}]+"
    SHAPE: ClassVar[str] = (
        rf"(?:\[\[{LABEL}\]\]|\[\({LABEL}\)\]|\(\[{LABEL}\]\)|\(\({LABEL}\)\)|\{{\{{{LABEL}\}}\}}"
        rf"|\[{LABEL}\]|\({LABEL}\)|\{{{LABEL}\}}|>{LABEL}\])"
    )
    NODE: ClassVar[str] = rf"[A-Za-z_][A-Za-z0-9_]*{SHAPE}?(?::::[A-Za-z0-9_-]+)?"
    GROUP: ClassVar[str] = rf"{NODE}(?:\s*&\s*{NODE})*"
    LINK: ClassVar[str] = (
        r"(?:(?:<-->|-\.->|-\.-|-->|---|==>|===|--o|--x)(?:\s*\|[^|]*\|)?"
        r"|--\s+(?:(?!-->).)+?\s+-->|-\.\s+(?:(?!\.->).)+?\s+\.->|==\s+(?:(?!==>).)+?\s+==>)"
    )
    ELEMENT: ClassVar[re.Pattern[str]] = re.compile(rf"{NODE}|{GROUP}(?:\s*{LINK}\s*{GROUP})+")

    def __init__(self, lines: List[str], line: int) -> None:
        self.lines = lines
        self.line = line

    def _message(self, reason: str) -> str:
        return f"Mermaid block at line {self.line}: {reason}."

    def _is_flag(self, text: str, position: int) -> bool:
        return bool(self.FLAG_ID.search(text[:position])) and bool(self.FLAG_REST.match(text, position))

    def _balanced(self, text: str) -> bool:
        if text.count('"') % 2:
            return False
        bare = self.QUOTED.sub("q", text)
        closers = dict(self.PAIRS)
        expected: List[str] = []
        for position, character in enumerate(bare):
            if character in closers:
                expected.append(closers[character])
            elif character == ">" and not expected and self._is_flag(bare, position):
                expected.append("]")
            elif character in closers.values() and (not expected or expected.pop() != character):
                return False
        return not expected

    def _accepted(self, text: str) -> bool:
        words = text.split()
        if words[0] == "direction":
            return len(words) == 2 and words[1] in self.DIRECTIONS
        if text.startswith(self.STATEMENTS):
            return True
        return bool(self.ELEMENT.fullmatch(self.QUOTED.sub("q", text)))

    def _flowchart_line(self, text: str, number: int, opened: List[Tuple[str, int]], balanced: bool) -> List[str]:
        word = text.split()[0]
        if word == "subgraph":
            opened.append((word, number))
        elif text == "end":
            if not opened:
                return [self._message(f"line {number}: end without a block")]
            opened.pop()
        elif balanced and not self._accepted(text):
            return [self._message(f"line {number}: {text!r} is no node, edge or statement")]
        return []

    def _sequence_line(self, text: str, number: int, opened: List[Tuple[str, int]]) -> List[str]:
        word = text.split()[0]
        if word in self.OPENERS:
            opened.append((word, number))
        elif text == "end":
            if not opened:
                return [self._message(f"line {number}: end without a block")]
            opened.pop()
        for branch, opener in self.BRANCHES:
            if word == branch and all(name != opener for name, _ in opened):
                return [self._message(f"line {number}: {word} outside alt or par")]
        return []

    def problems(self) -> List[str]:
        content = [
            (self.line + index + 1, line.strip())
            for index, line in enumerate(self.lines)
            if line.strip() and not line.strip().startswith("%%")
        ]
        if not content:
            return [self._message("the block is empty")]
        header = content[0][1].split()
        diagram = header[0]
        if diagram not in self.DIAGRAMS:
            return [self._message(f"unknown diagram type {diagram!r}")]
        found: List[str] = []
        if diagram in self.FLOWCHARTS and (len(header) < 2 or header[1] not in self.DIRECTIONS):
            found.append(self._message(f"no direction after {diagram}"))
        opened: List[Tuple[str, int]] = []
        for position, (number, text) in enumerate(content):
            balanced = self._balanced(text)
            if not balanced:
                found.append(self._message(f"line {number}: unbalanced brackets"))
            if position == 0:
                continue
            if diagram in self.FLOWCHARTS:
                found.extend(self._flowchart_line(text, number, opened, balanced))
            elif diagram == "sequenceDiagram":
                found.extend(self._sequence_line(text, number, opened))
        found.extend(self._message(f"a block opened at line {number} is not closed with end") for _, number in opened)
        return found
