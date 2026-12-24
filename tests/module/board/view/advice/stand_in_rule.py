from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Mapping, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.start.rule.rule import StartRule


class StandInRule(StartRule):
    """A start rule for the tests of the advice: ``judge`` returns the given verdicts.

    Attributes:
        verdicts (Mapping[str, StartVerdict]): The verdict of each ticket the advice may judge.
        judged (List[Tuple[str, List[str], Set[str]]]): Each call of ``judge``: the ticket, the group and the running.
    """

    def __init__(self, root: Path, config: HarnessConfig, verdicts: Mapping[str, StartVerdict]) -> None:
        super().__init__(root, config)
        self.verdicts = verdicts
        self.judged: List[Tuple[str, List[str], Set[str]]] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict:
        self.judged.append((row.id, list(group), set(running)))
        return self.verdicts[row.id]
