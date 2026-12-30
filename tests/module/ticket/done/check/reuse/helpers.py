from __future__ import annotations

from pathlib import Path
from typing import Dict

from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.done.check.helpers import CLEAN, TICKET_ID, a_project, write

MARKER = "kept from the earlier run\n"
TICKET_FOLDER = f"docs/tickets/{TICKET_ID}"
PACK_CHECKS = ["python-install", "python-lint", "python-typecheck", "python-test"]


def a_clean_project(tmp_path: Path, text: str = CLEAN) -> Path:
    """Build the sample project with its own source file written."""
    root = a_project(tmp_path)
    write(root, "src/feature.py", text)
    return root


def verdict_file(root: Path) -> VerdictFile:
    """Give the verdict file of the ticket."""
    return VerdictFile(root / ".git", TICKET_ID)


def mark_evidence(root: Path) -> Dict[str, Path]:
    """Overwrite the evidence file of each check of the pack with a marker, and give the files by check name."""
    outputs = {check.name: check.output for check in verdict_file(root).read().checks}
    marked = {name: root / str(outputs[name]) for name in PACK_CHECKS}
    for path in marked.values():
        path.write_text(MARKER, encoding="utf-8")
    return marked


def rewritten(marked: Dict[str, Path]) -> Dict[str, bool]:
    """Tell, for each marked evidence file, whether a check has written it again."""
    return {name: path.read_text(encoding="utf-8") != MARKER for name, path in marked.items()}


def evidence_folder(root: Path) -> Path:
    """Give the folder of the evidence files of the ticket."""
    return TicketFlow(root).folder(TICKET_ID) / "tests-evidences"
