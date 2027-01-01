from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.module.board.babysit.build.build import FixBuild
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class AgentBuild(FixBuild):
    """A build that runs no agent: it writes the fix files the way an integrated hand-off leaves them.

    ``writes`` maps a ticket to the content of each file its fix changes, and ``failure`` is the message of a
    check that still fails after its retry, with which nothing is written. It also writes the test files of the
    round's test-writer tasks, each longer than the line bound of the project.
    """

    TEST_CONTENT: ClassVar[str] = "".join(f"checked_{index} = {index}\n" for index in range(30))

    def __init__(self, root: Path, writes: Dict[str, Dict[str, str]]) -> None:
        super().__init__(root)
        self.folder = root
        self.writes = writes
        self.failure: Optional[str] = None
        self.built: List[str] = []

    async def build(self, ticket_id: str) -> Optional[str]:
        self.built.append(ticket_id)
        if self.failure is not None:
            return self.failure
        for name, content in self.writes[ticket_id].items():
            (self.folder / name).write_text(content, encoding="utf-8", newline="\n")
        for task in TicketPlanFile(self.folder / "docs" / "tickets" / ticket_id).tasks():
            if task.agent != "test-writer" or not task.title.startswith(f"{ticket_id}-r"):
                continue
            for name in task.files:
                test = self.folder / name
                test.parent.mkdir(parents=True, exist_ok=True)
                test.write_text(self.TEST_CONTENT, encoding="utf-8", newline="\n")
        return None
