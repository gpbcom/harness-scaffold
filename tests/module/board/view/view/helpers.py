from __future__ import annotations

# Standard library imports
import asyncio
import io
import json
import os
import re
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, Coroutine, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.entry.entry import CacheEntry
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from tests.module.board.board.sample_roadmap import SampleRoadmap


class BoardViewProject:
    """A real Git project with a sample roadmap, and the console the board prints on."""

    HARNESS_YAML: ClassVar[str] = (
        "project:\n"
        "  name: demo\n"
        "languages: [python]\n"
        "git:\n"
        "  host: {host}\n"
        "project-management:\n"
        "  tool: {tool}\n"
        "ai-tools:\n"
        "  - {{id: claude-code, scope: project}}\n"
        "modules:\n"
        "  tickets: true\n"
        "  specs: true\n"
        "  board: true\n"
    )
    TICKET_LINE: ClassVar[str] = r"^    (backlog|ready|planned|running|review|done) (T\d+\.\d{2}) "
    PHASE_LINE: ClassVar[str] = r"^(P\d+) .* \[done (\d+)/(\d+)\]$"

    def __init__(
        self, folder: Path, tool: str = "none", host: str = "plain", phases: bool = True, malformed: bool = False
    ) -> None:
        self.base = folder
        self.root = folder / "project"
        self.stream = io.StringIO()
        self.console = TerminalConsole(ModeProbe(environment={}, stdout=self.stream, plain=True))
        self.root.mkdir(parents=True)
        (self.root / "harness.yaml").write_text(self.HARNESS_YAML.format(tool=tool, host=host), encoding="utf-8")
        if phases:
            SampleRoadmap().write(self.root, unknown_prerequisite=malformed)
        self.git("init", "--quiet", "--initial-branch=develop")
        self.git("config", "user.name", "Tester")
        self.git("config", "user.email", "tester@example.com")
        self.git("config", "commit.gpgsign", "false")
        self.commit("Start")

    ############################
    # Publicly Exposed Methods #
    ############################

    def git(self, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=self.root, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout

    def large_roadmap(self, phases: int, tickets_per_phase: int) -> List[str]:
        """Replace the sample roadmap with phases of tickets that wait for nothing, and give their IDs."""
        folder = self.root / SampleRoadmap.PHASES_FOLDER
        for page in folder.glob("*.md"):
            page.unlink()
        tickets: List[str] = []
        for phase in range(1, phases + 1):
            ids = [f"T{phase}.{number:02d}" for number in range(1, tickets_per_phase + 1)]
            rows = "".join(f"| {ticket} Work | Work | `src/a/` | Done |\n" for ticket in ids)
            (folder / f"{phase:02d}-p{phase}-part.md").write_text(
                f"# P{phase}: Part\n\n"
                "| Epic | Title | Goal | Done when | Tickets | Status |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                f"| E{phase}.1 | Work | Work | Done | {ids[0]} to {ids[-1]} | open |\n\n"
                f'### <a id="s{phase}"></a>S{phase}: Sprint\n\n'
                "| Ticket | Delivers | Where | Done when |\n"
                "| --- | --- | --- | --- |\n"
                f"{rows}",
                encoding="utf-8",
            )
            tickets.extend(ids)
        graph: Dict[str, Dict[str, Dict[str, List[str]]]] = {"tickets": {ticket: {"deps": []} for ticket in tickets}}
        (folder / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")
        self.commit("Large roadmap")
        return tickets

    def commit(self, subject: str) -> None:
        self.git("add", "--all")
        self.git("commit", "--quiet", "--allow-empty", "--message", subject)

    def worktree(self, branch: str, name: str) -> None:
        self.git("worktree", "add", "--quiet", "-b", branch, str(self.base / name))

    def plan(self, ticket: str, finished: bool = False) -> None:
        folder = self.root / "docs" / "tickets" / ticket
        folder.mkdir(parents=True, exist_ok=True)
        push = "**Push:** 🟢 Approved\n" if finished else ""
        (folder / "PLAN.md").write_text(f"# {ticket}\n\n**Plan:** 🟢 Approved\n{push}", encoding="utf-8")
        self.commit(f"Plan of the ticket {ticket}")

    def claim(self, ticket: str, person: str) -> None:
        now = datetime.now(UTC)
        record = ClaimRecord(
            ticket=ticket, person=person, verified=ClaimVerification.STATED, claimed_at=now, last_activity_at=now
        )
        ClaimFile(self.root).write(ClaimRegister(claims=[record]))

    def cache(self, columns: Dict[str, TicketState], age_s: Optional[int] = None) -> Path:
        cache_file = BoardCacheFile(self.root)
        entries = [CacheEntry(roadmap_id=ticket, column=column) for ticket, column in columns.items()]
        cache_file.write(BoardCache(entries=entries))
        path = cache_file.path()
        if age_s is not None:
            moment = time.time() - age_s
            os.utime(path, (moment, moment))
        return path

    def porcelain(self) -> str:
        return self.git("status", "--porcelain", "--untracked-files=all")

    def run(self, shown: Coroutine[None, None, ExitCode]) -> ExitCode:
        before = self.porcelain()
        code = asyncio.run(shown)
        assert self.porcelain() == before
        return code

    def output(self) -> str:
        return self.stream.getvalue()

    def columns(self) -> Dict[str, str]:
        found = re.findall(self.TICKET_LINE, self.output(), re.MULTILINE)
        return {ticket: column for column, ticket in found}

    def counts(self) -> Dict[str, Tuple[int, int]]:
        found = re.findall(self.PHASE_LINE, self.output(), re.MULTILINE)
        return {phase: (int(done), int(total)) for phase, done, total in found}

    def ticket_line(self, ticket: str) -> str:
        lines = [line for line in self.output().splitlines() if re.match(rf"^    \w+ {re.escape(ticket)} ", line)]
        assert len(lines) == 1, self.output()
        return lines[0]
