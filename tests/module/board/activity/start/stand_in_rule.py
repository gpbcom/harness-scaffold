from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Mapping, Sequence, Set, Tuple, Union

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.start.rule.rule import StartRule


class StandInRule(StartRule):
    """A start rule for the tests of the unclaimed tickets: ``judge`` returns or raises what is given.

    Attributes:
        outcomes (Mapping[str, Union[StartVerdict, Exception]]): The verdict or the error of each ticket judged.
        judged (List[Tuple[RoadmapTicketRow, List[str], Set[str]]]): Each call of ``judge``: the row, the group and
            the running.
    """

    def __init__(
        self, root: Path, config: HarnessConfig, outcomes: Mapping[str, Union[StartVerdict, Exception]]
    ) -> None:
        super().__init__(root, config)
        self.outcomes = outcomes
        self.judged: List[Tuple[RoadmapTicketRow, List[str], Set[str]]] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict:
        self.judged.append((row, list(group), set(running)))
        outcome = self.outcomes[row.id]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome
