from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.wording.catalog.catalog import WordingCatalog
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.wording.measure.measure import MeasureCheck
from hscaffold.module.spec.wording.wording import WordingCheck


class WordingSelection:
    """The wording and measure checks that a project switched on (UC-F4-08, A2).

    Attributes:
        catalog(Optional[WordingCatalog]): The wording settings given to each check, the shipped ones when ``None``.
        logger (Logger): The logger of the selection.
    """

    def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None:
        """Create the selection.

        Args:
            catalog(Optional[WordingCatalog]): The wording settings, the shipped ones on first use when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.catalog = catalog
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]:
        """Give the checks that are switched on.

        Args:
            enabled (Optional[Sequence[ClarificationCheck]]): The names switched on, all of ours when ``None``.

        Returns:
            List[SemanticCheck]: The wording check then the measure check, those whose name is in ``enabled``.

        Notes:
            - Other members of ``ClarificationCheck`` are passed over.
        """
        names = list(enabled) if enabled is not None else [ClarificationCheck.WORDING, ClarificationCheck.MEASURE]
        chosen: List[SemanticCheck] = []
        for name in names:
            match name:
                case ClarificationCheck.WORDING:
                    chosen.append(WordingCheck(self.catalog))
                case ClarificationCheck.MEASURE:
                    chosen.append(MeasureCheck(self.catalog))
                case _:
                    self.logger.debug("Left out the check %s.", name.value)
        self.logger.info("Kept the checks %s.", [check.NAME.value for check in chosen])
        return chosen
