from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal


class ClaudeCodeOutputReader(AgentOutputReader[Dict[str, JsonValue]]):
    """Read the JSON object that ``claude -p --output-format json`` prints into an agent output.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``claude-code``.
        DISPLAY_NAME (ClassVar[str]): The name of the tool in the logs.
        RESULT_KEY (ClassVar[str]): The key of the answer text.
        IS_ERROR_KEY (ClassVar[str]): The key that flags a failed run.
        STRUCTURED_KEY (ClassVar[str]): The key of the structured result.
        USAGE_KEY (ClassVar[str]): The key of the usage of each model.
        INPUT_TOKENS_KEY (ClassVar[str]): The key of the input tokens of a model.
        OUTPUT_TOKENS_KEY (ClassVar[str]): The key of the output tokens of a model.
        DENIALS_KEY (ClassVar[str]): The key of the permission denials.
        DENIAL_TOOL_KEY (ClassVar[str]): The key of the tool of one denial.
        SHELL_TOOL (ClassVar[str]): The name Claude Code gives its shell tool.
        SANDBOX_HOOK (ClassVar[str]): The hook name under which a denied command is recorded.
        logger (Logger): Logger instance.

    Notes:
        - A failed exit code with a readable result is only a warning: Claude Code reports its own errors in the
          object, under ``is_error``.
        - Every denied shell command is recorded as a refusal of the sandbox.
    """

    ADAPTER_ID: ClassVar[str] = "claude-code"
    DISPLAY_NAME: ClassVar[str] = "Claude Code"
    RESULT_KEY: ClassVar[str] = "result"
    IS_ERROR_KEY: ClassVar[str] = "is_error"
    STRUCTURED_KEY: ClassVar[str] = "structured_output"
    USAGE_KEY: ClassVar[str] = "modelUsage"
    INPUT_TOKENS_KEY: ClassVar[str] = "inputTokens"
    OUTPUT_TOKENS_KEY: ClassVar[str] = "outputTokens"
    DENIALS_KEY: ClassVar[str] = "permission_denials"
    DENIAL_TOOL_KEY: ClassVar[str] = "tool_name"
    SHELL_TOOL: ClassVar[str] = "Bash"
    SANDBOX_HOOK: ClassVar[str] = "sandbox"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, or None for the module's own.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_exit_code(self, exit_code: int, stderr: str) -> None:
        """Warn about a failed exit code, as the object itself says whether the run failed.

        Args:
            exit_code (int): The exit code of the tool.
            stderr (str): The error output of the tool, of which only the length is logged.
        """
        if exit_code != 0:
            self.logger.warning(
                "%s exited with code %d, with %d characters on stderr: its output is read anyway.",
                self.DISPLAY_NAME,
                exit_code,
                len(stderr),
            )

    def _parse(self, stdout: str) -> Dict[str, JsonValue]:
        """Parse the standard output as one JSON object.

        Args:
            stdout (str): The standard output of the tool.

        Returns:
            Dict[str, JsonValue]: The object.

        Raises:
            SEAdapterOutputUnreadable: If the output is not JSON or not a JSON object.
        """
        return self._json_object(stdout, "The output")

    def _text(self, payload: Dict[str, JsonValue]) -> str:
        """Take the text result of a run that did not fail.

        Args:
            payload (Dict[str, JsonValue]): The output object.

        Returns:
            str: The ``result`` text.

        Raises:
            SEAdapterOutputUnreadable: If the object has no text result or reports an error.
        """
        text = payload.get(self.RESULT_KEY)
        if not isinstance(text, str):
            self.logger.error("The %s output has no text result.", self.DISPLAY_NAME)
            raise self._unreadable("The output has no text result.")
        if payload.get(self.IS_ERROR_KEY) is True:
            self.logger.error("The %s output reports an error.", self.DISPLAY_NAME)
            raise self._unreadable("The tool reported an error.")
        return text

    def _result(self, payload: Dict[str, JsonValue], text: str) -> Optional[Dict[str, JsonValue]]:
        """Read the structured result, or the text when it is a JSON object.

        Args:
            payload (Dict[str, JsonValue]): The output object.
            text (str): The ``result`` text.

        Returns:
            Optional[Dict[str, JsonValue]]: The structured result, or None.
        """
        structured = payload.get(self.STRUCTURED_KEY)
        if isinstance(structured, dict):
            self.logger.debug("The output holds a structured result.")
            return structured
        return super()._result(payload, text)

    def _tokens(self, payload: Dict[str, JsonValue]) -> Optional[Dict[str, int]]:
        """Read the tokens used per model.

        Args:
            payload (Dict[str, JsonValue]): The output object.

        Returns:
            Optional[Dict[str, int]]: The tokens per model, or None when absent or malformed.
        """
        usage = payload.get(self.USAGE_KEY)
        if not isinstance(usage, dict):
            self.logger.debug("The output holds no model usage.")
            return None
        tokens: Dict[str, int] = {}
        for model, entry in usage.items():
            if not isinstance(entry, dict):
                self.logger.warning("The model usage of the output is malformed.")
                return None
            used = entry.get(self.INPUT_TOKENS_KEY)
            produced = entry.get(self.OUTPUT_TOKENS_KEY)
            if isinstance(used, bool) or not isinstance(used, int):
                return None
            if isinstance(produced, bool) or not isinstance(produced, int):
                return None
            tokens[model] = used + produced
        return tokens

    def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]:
        """Read the shell commands that the permission denials name as refusals of the sandbox.

        Args:
            payload (Dict[str, JsonValue]): The output object.

        Returns:
            Optional[List[HookRefusal]]: One refusal per denied shell command, or None when there is no list of denials.
        """
        denials = payload.get(self.DENIALS_KEY)
        if not isinstance(denials, list):
            self.logger.debug("The output holds no list of permission denials.")
            return None
        refusals = [
            HookRefusal(hook=self.SANDBOX_HOOK, tool=AgentTool.SHELL)
            for denial in denials
            if isinstance(denial, dict) and denial.get(self.DENIAL_TOOL_KEY) == self.SHELL_TOOL
        ]
        self.logger.debug("The output names %d denied shell commands.", len(refusals))
        return refusals
