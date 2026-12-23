from __future__ import annotations

# Standard library imports
import io
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.ticket.assignee.assignee import TicketAssignee
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.lookup.stand_in_lookup import StandInLookup
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool

NOW = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: jira
  site: https://demo.atlassian.net
  project: DEMO
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: true
  board: true
"""

PERSON = (
    "  - {{id: {id}, name: Person {id}, git-account: {id}, pm-account: {id},"
    " email: {id}@example.com, roles: [developer]}}\n"
)

ROLES = """\
  roles:
  - {name: developer, take-over: false}
  approvers:
    plan: [developer]
    push: [developer]
    release: [developer]
"""


def write_harness(root: Path, people: Optional[Sequence[str]] = None) -> None:
    text = HARNESS_YAML
    if people is not None:
        text += "team:\n  people:\n" + "".join(PERSON.format(id=person) for person in people) + ROLES
    root.mkdir(parents=True, exist_ok=True)
    (root / "harness.yaml").write_text(text, encoding="utf-8")


def write_board(root: Path, items: Dict[str, str]) -> None:
    records = [
        BoardRecord(roadmap_id=ticket, kind=BoardItemKind.TICKET, title=f"Ticket {ticket}", tool_id=tool_id)
        for ticket, tool_id in items.items()
    ]
    BoardFile(root).write(BoardRegister(items=records))


def write_page(root: Path, ticket: str, assignee: Optional[str] = None) -> Path:
    page = root / "docs" / "tickets" / ticket / "TICKET.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    lines: List[str] = [f"# 🎫 {ticket}: A ticket", "", "**Status:** 📋 Planned"]
    if assignee is not None:
        lines.append(f"**Assignee:** @{assignee}")
    page.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return page


def write_settings(home: Path, person: Optional[str] = None) -> None:
    home.mkdir(parents=True, exist_ok=True)
    if person is not None:
        PersonalSettingsFile(home=home).record_me(person)


def console(answers: Sequence[str], interactive: bool = True) -> TerminalConsole:
    out = io.StringIO()
    keys = io.StringIO("".join(answer + "\n" for answer in answers))
    out.isatty = lambda: True  # type: ignore[method-assign]
    keys.isatty = lambda: interactive  # type: ignore[method-assign]
    environment = {"TERM": "xterm-256color", "COLUMNS": "400", "NO_COLOR": "1"}
    return TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))


def printed(console: TerminalConsole) -> str:
    stream = console.probe.out_stream()
    assert isinstance(stream, io.StringIO)
    return stream.getvalue()


def assignee(root: Path, home: Path, host: StandInHost, tool: StandInTool, console: TerminalConsole) -> TicketAssignee:
    return TicketAssignee(root, console=console, lookup=StandInLookup(host, tool), home=home, clock=lambda: NOW)
