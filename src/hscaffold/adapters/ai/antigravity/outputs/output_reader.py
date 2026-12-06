from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.models.agent_runs.outputs.exceptions import SEInvalidAgentOutputException
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.ai_adapters.exceptions import SEAdapterOutputUnreadable


class AntigravityOutputReader:
    """Read the JSON envelope that ``agy -p --output-format json`` prints into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``antigravity``.
        RESPONSE_KEY (ClassVar[str]): The key of the response text.
        ERROR_KEY (ClassVar[str]): The key of the error of the run.
        STATS_KEY (ClassVar[str]): The key of the statistics.
        MODELS_KEY (ClassVar[str]): The key of the statistics per model.
        TOKENS_KEY (ClassVar[str]): The key of the tokens of a model.
        TOTAL_KEY (ClassVar[str]): The key of the total of tokens of a model.
        logger (Logger): The logger of the reader.
    """

    ADAPTER_ID: ClassVar[str] = "antigravity"
    RESPONSE_KEY: ClassVar[str] = "response"
    ERROR_KEY: ClassVar[str] = "error"
    STATS_KEY: ClassVar[str] = "stats"
    MODELS_KEY: ClassVar[str] = "models"
    TOKENS_KEY: ClassVar[str] = "tokens"
    TOTAL_KEY: ClassVar[str] = "total"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, or None for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, cause: str) -> SEAdapterOutputUnreadable:
        """Build the error of an unreadable output.

        Args:
            cause (str): What is wrong, without any content of the output.

        Returns:
            SEAdapterOutputUnreadable: The error to raise.
        """
        return SEAdapterOutputUnreadable(self.ADAPTER_ID, cause, "Run the agent again.")

    def _envelope(self, stdout: str) -> Dict[str, JsonValue]:
        """Parse the standard output as one JSON object.

        Args:
            stdout (str): The standard output of the tool.

        Returns:
            Dict[str, JsonValue]: The envelope.

        Raises:
            SEAdapterOutputUnreadable: If the output is empty, not JSON or not a JSON object.
        """
        stripped = stdout.strip()
        if not stripped:
            self.logger.error("The Antigravity output is empty.")
            raise self._unreadable("The output is empty or was lost, for example when piped, so the run failed.")
        try:
            envelope = json.loads(stripped)
        except ValueError as error:
            self.logger.error("The Antigravity output is not JSON.")
            raise self._unreadable("The output is not JSON.") from error
        if not isinstance(envelope, dict):
            self.logger.error("The Antigravity output is not a JSON object.")
            raise self._unreadable("The output is not a JSON object.")
        return envelope

    def _text(self, envelope: Dict[str, JsonValue]) -> str:
        """Take the response of the envelope.

        Args:
            envelope (Dict[str, JsonValue]): The envelope of the run.

        Returns:
            str: The response text.

        Raises:
            SEAdapterOutputUnreadable: If the envelope reports an error or holds no text response.
        """
        if envelope.get(self.ERROR_KEY) is not None:
            self.logger.error("The Antigravity output reports an error.")
            raise self._unreadable("The output reports an error.")
        text = envelope.get(self.RESPONSE_KEY)
        if not isinstance(text, str):
            self.logger.error("The Antigravity output holds no text response.")
            raise self._unreadable("The output holds no text response.")
        return text

    def _tokens(self, envelope: Dict[str, JsonValue]) -> Optional[Dict[str, int]]:
        """Collect the total of tokens of each model.

        Args:
            envelope (Dict[str, JsonValue]): The envelope of the run.

        Returns:
            Optional[Dict[str, int]]: The totals per model, or None when none is an integer.
        """
        stats = envelope.get(self.STATS_KEY)
        models = stats.get(self.MODELS_KEY) if isinstance(stats, dict) else None
        tokens: Dict[str, int] = {}
        if isinstance(models, dict):
            for name, model in models.items():
                counts = model.get(self.TOKENS_KEY) if isinstance(model, dict) else None
                total = counts.get(self.TOTAL_KEY) if isinstance(counts, dict) else None
                if isinstance(total, int) and not isinstance(total, bool):
                    tokens[name] = total
        self.logger.debug("Counted the tokens of %d models.", len(tokens))
        return tokens if tokens else None

    def _result(self, text: str) -> Optional[Dict[str, JsonValue]]:
        """Read the structured result out of the text, when it is a JSON object.

        Args:
            text (str): The response text.

        Returns:
            Optional[Dict[str, JsonValue]]: The object, or None when the text is not one.
        """
        try:
            result = json.loads(text.strip())
        except ValueError:
            self.logger.debug("The Antigravity response is not JSON.")
            return None
        return result if isinstance(result, dict) else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the output of one headless Antigravity run.

        Args:
            stdout (str): The JSON envelope the tool printed.
            stderr (str): The error output of the tool, never quoted.
            exit_code (int): The exit code of the tool.

        Returns:
            AgentOutput: The text, the structured result and the tokens.

        Raises:
            SEAdapterOutputUnreadable: When the output is not a usable result.
        """
        if exit_code != 0:
            self.logger.error("Antigravity exited with code %d, with %d characters on stderr.", exit_code, len(stderr))
            raise self._unreadable(f"The tool exited with code {exit_code}.")
        envelope = self._envelope(stdout)
        text = self._text(envelope)
        try:
            output = AgentOutput(text=text, result=self._result(text), tokens=self._tokens(envelope))
        except SEInvalidAgentOutputException as error:
            self.logger.error("The Antigravity output is invalid.")
            raise self._unreadable("The output is not a valid agent output.") from error
        self.logger.info("Read the Antigravity output.")
        return output
