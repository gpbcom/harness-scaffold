from __future__ import annotations

# Standard library imports
from json import loads
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.module.adoption.inference.exception import SEInferenceAnswerUnreadableError


class InferenceAnswerReader:
    """Reads the conventions out of the answer of the inference agent (UC-F2-05).

    Attributes:
        ANSWER_KEY (ClassVar[str]): The key of the answer that lists the conventions.
        ACTION (ClassVar[str]): What to do when the answer cannot be read.
        logger (Logger): The logger of the reader.
    """

    ANSWER_KEY: ClassVar[str] = "conventions"
    ACTION: ClassVar[str] = "Run the inference again."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger of the reader.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _answer(self, output: AgentOutput) -> Dict[str, JsonValue]:
        """Find the answer object, in the structured result or else in the text.

        Args:
            output (AgentOutput): What the agent produced.

        Returns:
            Dict[str, JsonValue]: The answer object.

        Raises:
            SEInferenceAnswerUnreadableError: If the text is no JSON or holds no object.
        """
        if output.result is not None:
            self.logger.debug("The answer is the structured result.")
            return output.result
        try:
            answer = loads(output.text)
        except (ValueError, RecursionError) as error:
            self.logger.error("The answer is no JSON.")
            raise SEInferenceAnswerUnreadableError("The answer is no JSON.", self.ACTION) from error
        if not isinstance(answer, dict):
            self.logger.error("The answer is no JSON object.")
            raise SEInferenceAnswerUnreadableError("The answer is no JSON object.", self.ACTION)
        self.logger.debug("The answer is the JSON object of the text.")
        return answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, output: AgentOutput) -> List[InferredConvention]:
        """Read the valid conventions of an answer, in order.

        Args:
            output (AgentOutput): What the agent produced.

        Returns:
            List[InferredConvention]: The valid conventions, the invalid items left out.

        Raises:
            SEInferenceAnswerUnreadableError: If there is no answer object, or it lists no conventions.
        """
        items = self._answer(output).get(self.ANSWER_KEY)
        if not isinstance(items, list):
            self.logger.error("The answer holds no list of conventions.")
            raise SEInferenceAnswerUnreadableError("The answer holds no list of conventions.", self.ACTION)
        conventions: List[InferredConvention] = []
        for index, item in enumerate(items):
            try:
                conventions.append(InferredConvention.model_validate(item))
            except (SEInvalidModelException, ValidationError):
                self.logger.warning("Dropped the convention at index %d, which is invalid.", index)
        self.logger.info("Read %d conventions out of %d.", len(conventions), len(items))
        return conventions
