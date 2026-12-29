from __future__ import annotations

# Standard library imports
import datetime
from typing import Dict, List, NamedTuple, Optional, Tuple

# First-party imports
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.section.combination import Combination
from tests.layout.documentation.benchmark.data.section.context import Context
from tests.layout.documentation.benchmark.data.section.figure import Figure
from tests.layout.documentation.benchmark.data.section.need import Need
from tests.layout.documentation.benchmark.data.section.profile import Profile
from tests.layout.documentation.benchmark.data.source import Source


class Benchmark(NamedTuple):
    """The published benchmark, as ``docs/benchmark/benchmark.yaml`` states it (REQ-T11-10).

    Attributes:
        date (datetime.date): The day the sources were read.
        engine_version (str): The version of the engine scored.
        engine (str): The id of the engine among the contenders.
        key_figures (List[str]): The ids of the figures shown first.
        groups (Dict[str, str]): The title of each group by its id, in file order.
        criteria (List[Criterion]): The criteria, in file order.
        contenders (List[Contender]): The contenders, in file order.
        cells (List[Cell]): The cells of the matrix, in file order.
        coming_next (List[Tuple[str, str]]): The title and the roadmap ticket of each thing to come.
        ambiguity_groups (List[str]): The ids of the groups of part ``ambiguity``, in file order.
        profiles (List[Profile]): The profiles of the contenders but the engine, in file order.
        contexts (List[Context]): The situations and the tools that suit them, in file order.
        combinations (List[Combination]): The tools used together, in file order.
        needs (List[Need]): The needs another tool fits better, in file order.
        evidence (List[Figure]): The measured figures, in file order.
    """

    date: datetime.date
    engine_version: str
    engine: str
    key_figures: List[str]
    groups: Dict[str, str]
    criteria: List[Criterion]
    contenders: List[Contender]
    cells: List[Cell]
    coming_next: List[Tuple[str, str]]
    ambiguity_groups: List[str] = []
    profiles: List[Profile] = []
    contexts: List[Context] = []
    combinations: List[Combination] = []
    needs: List[Need] = []
    evidence: List[Figure] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    def cell(self, contender: str, criterion: str) -> Optional[Cell]:
        """Give the cell of one contender on one criterion.

        Args:
            contender (str): The id of the contender.
            criterion (str): The id of the criterion.

        Returns:
            Optional[Cell]: The cell, ``None`` when there is none.
        """
        found = (cell for cell in self.cells if cell.contender == contender and cell.criterion == criterion)
        return next(found, None)

    def scored(self) -> List[Contender]:
        """List the contenders that are scored, the engine included.

        Returns:
            List[Contender]: The scored contenders, in file order.
        """
        return [contender for contender in self.contenders if contender.scored]

    def matrix_groups(self) -> List[str]:
        """List the groups shown in the matrix.

        Returns:
            List[str]: The ids of the groups not of part ``ambiguity``, in file order.
        """
        return [group for group in self.groups if group not in self.ambiguity_groups]

    def profile(self, contender: str) -> Optional[Profile]:
        """Give the profile of one contender.

        Args:
            contender (str): The id of the contender.

        Returns:
            Optional[Profile]: The profile, ``None`` when there is none.
        """
        return next((profile for profile in self.profiles if profile.contender == contender), None)

    def every_source(self) -> List[Source]:
        """List every source of the benchmark.

        Returns:
            List[Source]: The sources of the contenders, cells, profiles, contexts, combinations, needs and figures,
                in file order, repeats kept.
        """
        listed: List[List[Source]] = [
            *(contender.sources for contender in self.contenders),
            *(cell.sources for cell in self.cells),
            *(profile.sources for profile in self.profiles),
            *(context.sources for context in self.contexts),
            *(combination.sources for combination in self.combinations),
            *(need.sources for need in self.needs),
            *(figure.sources for figure in self.evidence),
        ]
        return [source for sources in listed for source in sources]
