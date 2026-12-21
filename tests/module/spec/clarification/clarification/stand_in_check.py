from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import Callable, ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.tree.tree import SpecTree


class StandInCheck(SemanticCheck):
    """A semantic check that raises what its builder returns, and that fails if the builder does.

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The check it stands in for.
        build (Callable[[], List[ClarificationFinding]]): Builds the findings, each time the check runs.
        given_notices (List[str]): The notices the check leaves each time it runs.
        run_count (int): How many times the check ran.
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING

    def __init__(
        self,
        build: Callable[[], List[ClarificationFinding]],
        notices: Sequence[str] = (),
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            build (Callable[[], List[ClarificationFinding]]): Builds the findings.
            notices (Sequence[str]): The notices the check leaves when it runs.
            logger (Optional[Logger]): Logger to use.
        """
        super().__init__(logger)
        self.build = build
        self.given_notices = list(notices)
        self.run_count = 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Give what the builder builds.

        Args:
            tree (SpecTree): The pages, not read.
            config (HarnessConfig): The configuration, not read.

        Returns:
            List[ClarificationFinding]: The findings.
        """
        self.run_count += 1
        self.notices = list(self.given_notices)
        return self.build()
