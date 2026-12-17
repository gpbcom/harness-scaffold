from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader


class JsonEnvelopeReader(AgentOutputReader[Dict[str, JsonValue]]):
    """Reader of the JSON envelope that the Gemini family prints with ``-p --output-format json``.

    Attributes:
        RESPONSE_KEY (ClassVar[str]): The key of the response text.
        ERROR_KEY (ClassVar[str]): The key of an error the tool reports.
        STATS_KEY (ClassVar[str]): The key of the statistics.
        MODELS_KEY (ClassVar[str]): The key of the statistics of each model.
        TOKENS_KEY (ClassVar[str]): The key of the tokens of a model.
        TOTAL_KEY (ClassVar[str]): The key of the total of tokens of a model.

    Notes:
        - Gemini CLI and Antigravity CLI print the same envelope: each subclass only names its tool.
        - An empty output is a failed run, for the envelope is lost when the tool's output is piped and it fails.
    """

    RESPONSE_KEY: ClassVar[str] = "response"
    ERROR_KEY: ClassVar[str] = "error"
    STATS_KEY: ClassVar[str] = "stats"
    MODELS_KEY: ClassVar[str] = "models"
    TOKENS_KEY: ClassVar[str] = "tokens"
    TOTAL_KEY: ClassVar[str] = "total"

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, stdout: str) -> Dict[str, JsonValue]:
        """Parse the standard output as one envelope that reports no error.

        Args:
            stdout (str): The standard output of the tool.

        Returns:
            Dict[str, JsonValue]: The envelope.

        Raises:
            SEAdapterOutputUnreadable: If the output is empty, not a JSON object or reports an error.
        """
        stripped = stdout.strip()
        if not stripped:
            self.logger.error("The %s output is empty.", self.DISPLAY_NAME)
            raise self._unreadable("The output is empty or was lost, for example when piped, so the run failed.")
        envelope = self._json_object(stripped, "The output")
        if envelope.get(self.ERROR_KEY) is not None:
            self.logger.error("The %s output reports an error.", self.DISPLAY_NAME)
            raise self._unreadable("The output reports an error.")
        return envelope

    def _text(self, payload: Dict[str, JsonValue]) -> str:
        """Take the response of the envelope.

        Args:
            payload (Dict[str, JsonValue]): The envelope of the run.

        Returns:
            str: The response text.

        Raises:
            SEAdapterOutputUnreadable: If the envelope holds no text response.
        """
        text = payload.get(self.RESPONSE_KEY)
        if not isinstance(text, str):
            self.logger.error("The %s output holds no text response.", self.DISPLAY_NAME)
            raise self._unreadable("The output holds no text response.")
        return text

    def _tokens(self, payload: Dict[str, JsonValue]) -> Optional[Dict[str, int]]:
        """Collect the total of tokens of each model.

        Args:
            payload (Dict[str, JsonValue]): The envelope of the run.

        Returns:
            Optional[Dict[str, int]]: The total per model, or None when none is an integer.
        """
        stats = payload.get(self.STATS_KEY)
        models = stats.get(self.MODELS_KEY) if isinstance(stats, dict) else None
        tokens: Dict[str, int] = {}
        if isinstance(models, dict):
            for name, model in models.items():
                counts = model.get(self.TOKENS_KEY) if isinstance(model, dict) else None
                total = counts.get(self.TOTAL_KEY) if isinstance(counts, dict) else None
                if isinstance(total, int) and not isinstance(total, bool):
                    tokens[name] = total
        self.logger.debug("Counted the %s tokens of %d models.", self.DISPLAY_NAME, len(tokens))
        return tokens if tokens else None
