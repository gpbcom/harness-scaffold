from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.inference.answer.answer import InferenceAnswer
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention


class InferenceAnswerReader:
    """Reads the conventions out of the answer of the inference agent (UC-F2-05).

    Attributes:
        logger (Logger): The logger of the reader.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger of the reader.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, answer: InferenceAnswer) -> List[InferredConvention]:
        """Read the valid conventions of an answer, in order.

        Args:
            answer (InferenceAnswer): The validated answer of the agent.

        Returns:
            List[InferredConvention]: The valid conventions, the invalid items left out.
        """
        conventions: List[InferredConvention] = []
        for index, item in enumerate(answer.conventions):
            try:
                conventions.append(InferredConvention.model_validate(item))
            except (SEInvalidModelException, ValidationError):
                self.logger.warning("Dropped the convention at index %d, which is invalid.", index)
        self.logger.info("Read %d conventions out of %d.", len(conventions), len(answer.conventions))
        return conventions
