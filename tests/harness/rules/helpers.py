"""Read the TKT rules: the short index every session loads and the page of each rule (TKT-22, LV-P0-08).

``.claude/rules/tickets.md`` holds one entry per rule, ``- <a id="tkt-<n>"></a>[**TKT-<n>**](<page>) **<title>.**
<statement>``, its statement wrapped on at most three more lines indented by two spaces. The full text of each rule is
its page ``docs/harness/rules/tkt-<n>.md``, under ``# <a id="tkt-<n>"></a>TKT-<n>: <title>``.
"""

from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple

ROOT = Path(__file__).resolve().parents[3]
INDEX = ".claude/rules/tickets.md"
PAGES = "docs/harness/rules"
ENTRY = re.compile(r'^- <a id="tkt-(\d+)"></a>\[\*\*TKT-(\d+)\*\*\]\(([^)\s]+)\) \*\*(.+?)\.\*\*(.*)$')
PAGE_HEADING = re.compile(r'^# <a id="tkt-(\d+)"></a>TKT-(\d+): (.+)$')
# The byte budgets of TKT-22: CLAUDE.md, the AGENT.md it imports and every .claude/rules/*.md, then the index alone.
# Harness-Scaffold's AGENT.md is SimpleERP's, verbatim, under a section of its own (D21), so the budget is SimpleERP's
# 48,500 bytes plus that section's 12,000, 1,000 more for the runnables and the rules of D36, and 500 more for the
# five rows of LV-P0-01, the rules AGENT.md kept by review until then, and 500 more for the index entry of TKT-35, the
# API throttle that D41 asks of the bootstrap harness, and 500 more for the index entry of TKT-36, the verified assignee
# that D44 asks of the bootstrap harness, and 500 more for the rows of REQ-T01-09, REQ-T01-10, REQ-T06-20 and
# REQ-T06-21, the rules of the runnables and the agent calls.
ALWAYS_LOADED_BUDGET = 63_500
INDEX_BUDGET = 12_500
STATEMENT_LINES_MAX = 3


def index_text() -> str:
    return (ROOT / INDEX).read_text(encoding="utf-8")


def entries(text: str) -> List[Tuple[int, int, str, str, List[str]]]:
    """Return every entry of an index (number, ID shown, link, title, lines), with the lines that continue it."""
    found: List[Tuple[int, int, str, str, List[str]]] = []
    for line in text.splitlines():
        match = ENTRY.match(line)
        if match:
            number, shown, target, title, _ = match.groups()
            found.append((int(number), int(shown), target, title, [line]))
        elif found and line.startswith("  ") and line.strip():
            found[-1][4].append(line)
    return found


def rule_numbers() -> List[int]:
    """Return the number of every rule of the index, in order."""
    return sorted(entry[0] for entry in entries(index_text()))


def page_numbers(folder: Path) -> Set[int]:
    """Return the number of every rule page of ``folder`` whose heading names its own rule."""
    numbers: Set[int] = set()
    for path in folder.glob("tkt-*.md"):
        first = path.read_text(encoding="utf-8").splitlines()[:1]
        match = PAGE_HEADING.match(first[0]) if first else None
        if match and match.group(1) == match.group(2) and path.name == f"tkt-{match.group(1)}.md":
            numbers.add(int(match.group(1)))
    return numbers


def page_text(number: int) -> str:
    return (ROOT / PAGES / f"tkt-{number}.md").read_text(encoding="utf-8")


def always_loaded() -> Dict[str, int]:
    """Return the size in bytes of each file every session loads."""
    names = [
        "CLAUDE.md",
        "AGENT.md",
        *sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / ".claude/rules").glob("*.md")),
    ]
    return {name: len((ROOT / name).read_bytes()) for name in names}
