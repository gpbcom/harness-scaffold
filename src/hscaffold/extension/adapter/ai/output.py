from __future__ import annotations

# Standard library imports
import json
import re
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, Dict, Generic, List, Optional, Tuple, TypeVar

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.run.output.exception import SEInvalidAgentOutputException
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal

PayloadT = TypeVar("PayloadT")


class AgentOutputReader(ABC, Generic[PayloadT]):
    """Base of every reader of a headless run, which turns what an AI tool printed into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, set by each reader.
        DISPLAY_NAME (ClassVar[str]): The name of the tool in the logs, set by each reader.
        ACTION (ClassVar[str]): What to do when the output is unreadable.
        RATE_LIMIT_PATTERNS (ClassVar[Tuple[str, ...]]): The regular expressions of the tool's recorded rate-limit
            answer, empty for a tool with no recorded answer.
        logger (Logger): The logger of the reader.

    Notes:
        - A rate-limit answer is checked first, whatever the exit code and whether or not the output parses.
        - The patterns of ``RATE_LIMIT_PATTERNS`` come only from a tool's recorded rate-limit answer.
        - The standard output and the error output are searched for them, but never logged or quoted.
        - ``read`` is otherwise the same for every tool: the exit code is checked, the standard output is parsed into
          the tool's payload (``PayloadT``), then the text, the structured result, the tokens, the tool calls and the
          hook refusals are taken from it.
        - The tool calls and the refusals are not known (None) by default. A reader overrides ``_tool_calls`` or
          ``_refusals`` only for a tool known to report them.
        - **The standard output and the error output are never logged or quoted**, as they may hold secrets.
    """

    ADAPTER_ID: ClassVar[str]
    DISPLAY_NAME: ClassVar[str]
    ACTION: ClassVar[str] = "Run the agent again."
    RATE_LIMIT_PATTERNS: ClassVar[Tuple[str, ...]] = ()

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, or None for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    @abstractmethod
    def _parse(self, stdout: str) -> PayloadT:
        """Parse the standard output into the payload of the tool.

        Args:
            stdout (str): The standard output of the tool.

        Returns:
            PayloadT: The payload.

        Raises:
            SEAdapterOutputUnreadable: When the output is not in the form the tool prints.
        """

    @abstractmethod
    def _text(self, payload: PayloadT) -> str:
        """Take the answer text out of the payload.

        Args:
            payload (PayloadT): The parsed output.

        Returns:
            str: The answer text.

        Raises:
            SEAdapterOutputUnreadable: When the payload holds no answer text.
        """

    def _unreadable(self, cause: str) -> SEAdapterOutputUnreadable:
        """Build the error of an unreadable output.

        Args:
            cause (str): What is wrong, without any content of the output.

        Returns:
            SEAdapterOutputUnreadable: The error to raise.
        """
        return SEAdapterOutputUnreadable(self.ADAPTER_ID, cause, self.ACTION)

    def _check_exit_code(self, exit_code: int, stderr: str) -> None:
        """Refuse a run whose tool exited with a failure.

        Args:
            exit_code (int): The exit code of the tool.
            stderr (str): The error output of the tool, of which only the length is logged.

        Raises:
            SEAdapterOutputUnreadable: When the exit code is not 0.
        """
        if exit_code != 0:
            self.logger.error(
                "%s exited with code %d, with %d characters on stderr.", self.DISPLAY_NAME, exit_code, len(stderr)
            )
            raise self._unreadable(f"The tool exited with code {exit_code}.")

    def _json_object(self, text: str, subject: str) -> Dict[str, JsonValue]:
        """Parse a text that must be one JSON object.

        Args:
            text (str): The text to parse, never logged.
            subject (str): What the text is, as the subject of a sentence, such as ``The output``.

        Returns:
            Dict[str, JsonValue]: The object.

        Raises:
            SEAdapterOutputUnreadable: When the text is not JSON or not a JSON object.
        """
        try:
            parsed = json.loads(text)
        except ValueError as error:
            self.logger.error("%s of %s is not JSON.", subject, self.DISPLAY_NAME)
            raise self._unreadable(f"{subject} is not JSON.") from error
        if not isinstance(parsed, dict):
            self.logger.error("%s of %s is not a JSON object.", subject, self.DISPLAY_NAME)
            raise self._unreadable(f"{subject} is not a JSON object.")
        return parsed

    def _result(self, payload: PayloadT, text: str) -> Optional[Dict[str, JsonValue]]:
        """Read the structured result out of the answer text, when it is a JSON object.

        Args:
            payload (PayloadT): The parsed output, not read here.
            text (str): The answer text.

        Returns:
            Optional[Dict[str, JsonValue]]: The object, or None when the text is not one.
        """
        try:
            result = json.loads(text.strip())
        except ValueError:
            self.logger.debug("The %s answer is not JSON.", self.DISPLAY_NAME)
            return None
        return result if isinstance(result, dict) else None

    def _tokens(self, payload: PayloadT) -> Optional[Dict[str, int]]:
        """Count the tokens of the run, none by default.

        Args:
            payload (PayloadT): The parsed output, not read here.

        Returns:
            Optional[Dict[str, int]]: Always None, for a tool that reports no tokens.
        """
        return None

    def _tool_calls(self, payload: PayloadT) -> Optional[Dict[str, int]]:
        """Count the tool calls of the run by generic tool, not known by default.

        Args:
            payload (PayloadT): The parsed output, not read here.

        Returns:
            Optional[Dict[str, int]]: Always None, for a tool that reports no tool calls.
        """
        return None

    def _refusals(self, payload: PayloadT) -> Optional[List[HookRefusal]]:
        """List the hook refusals of the run, not known by default.

        Args:
            payload (PayloadT): The parsed output, not read here.

        Returns:
            Optional[List[HookRefusal]]: Always None, for a tool that reports no refusals.
        """
        return None

    def _rate_limited(self, stdout: str, stderr: str, exit_code: int) -> bool:
        """Tell whether the run ended on the recorded rate-limit answer of the tool.

        Args:
            stdout (str): What the tool printed, searched but never logged or quoted.
            stderr (str): The error output of the tool, searched but never logged or quoted.
            exit_code (int): The exit code of the tool, not read here but there for a reader that overrides the method.

        Returns:
            bool: True when a pattern of ``RATE_LIMIT_PATTERNS`` is found in either output.
        """
        return any(re.search(pattern, output) for pattern in self.RATE_LIMIT_PATTERNS for output in (stdout, stderr))

    ############################
    # Publicly Exposed Methods #
    ############################

    def tells_rate_limit(self) -> bool:
        """Tell whether the reader knows the rate-limit answer of the tool.

        Returns:
            bool: True when ``RATE_LIMIT_PATTERNS`` is not empty.
        """
        return bool(self.RATE_LIMIT_PATTERNS)

    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the output of one headless run.

        Args:
            stdout (str): What the tool printed.
            stderr (str): The error output of the tool, searched for a rate-limit answer, never parsed or quoted.
            exit_code (int): The exit code of the tool.

        Returns:
            AgentOutput: The text, the structured result, the tokens, the tool calls and the hook refusals, or only the
                rate-limit mark for a rate-limit answer.

        Raises:
            SEAdapterOutputUnreadable: When the output is not a usable result.
        """
        if self._rate_limited(stdout, stderr, exit_code):
            self.logger.warning("%s answered with a rate limit.", self.DISPLAY_NAME)
            return AgentOutput(rate_limited=True)
        self._check_exit_code(exit_code, stderr)
        payload = self._parse(stdout)
        text = self._text(payload)
        try:
            output = AgentOutput.model_validate(
                {
                    "text": text,
                    "result": self._result(payload, text),
                    "tokens": self._tokens(payload),
                    "tool_calls": self._tool_calls(payload),
                    "refusals": self._refusals(payload),
                }
            )
        except SEInvalidAgentOutputException as error:
            self.logger.error("The %s output is not a valid agent output.", self.DISPLAY_NAME)
            raise self._unreadable("The output is not a valid agent output.") from error
        self.logger.info("Read the %s output.", self.DISPLAY_NAME)
        return output
