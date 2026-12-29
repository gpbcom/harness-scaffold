from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence, Set

# First-party imports
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.scenario.store.store import ScenarioStore


class CommitScenarios:
    """The scenarios a run on a commit plays.

    Attributes:
        store (ScenarioStore): The store of the scenario files.
        logger (Logger): The logger of the selection.

    Notes:
        - The regression scripts of the delivered releases come first, then the scenarios of the ticket's items
          (UC-F8-03).
    """

    def __init__(self, store: ScenarioStore, logger: Optional[Logger] = None) -> None:
        """Create the selection.

        Args:
            store (ScenarioStore): The store of the scenario files.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.store = store
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def select(
        self,
        delivered: Sequence[str],
        current: Optional[str],
        spec_ids: Sequence[str],
        known_ids: Optional[Sequence[str]] = None,
    ) -> List[QaScenario]:
        """Select the scenarios of a run on a commit.

        Args:
            delivered (Sequence[str]): The delivered releases, whose every scenario is played.
            current (Optional[str]): The release being built, ``None`` for none.
            spec_ids (Sequence[str]): The specification IDs of the ticket's items.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, unchecked when ``None``.

        Returns:
            List[QaScenario]: The scenarios, each ID once, sorted by ID.

        Notes:
            - A scenario ID met twice keeps the first one met.
            - The errors of ``ScenarioStore.read`` for a refused file are not caught.
        """
        selected: Dict[str, QaScenario] = {}
        for release in delivered:
            for scenario in self.store.read(release, known_ids):
                selected.setdefault(scenario.id, scenario)
        regression_count = len(selected)
        self.logger.debug("Selected %d regression scenarios.", regression_count)
        if current is not None:
            items: Set[str] = set(spec_ids)
            for scenario in self.store.read(current, known_ids):
                if items.intersection(scenario.spec_refs):
                    selected.setdefault(scenario.id, scenario)
            self.logger.debug("Added %d scenarios of the ticket's items.", len(selected) - regression_count)
        self.logger.info("Selected %d scenarios for the commit run.", len(selected))
        return [selected[scenario_id] for scenario_id in sorted(selected)]
