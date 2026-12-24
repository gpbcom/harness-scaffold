from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.hooks.models.shell_segment import ShellSegment
from bootstrap_harness.hooks.pre_tool_use_guard import PreToolUseGuard
from bootstrap_harness.hooks.shell.bash_command_reader import BashCommandReader
from bootstrap_harness.models.json_types import JsonTypes


class ChecksGuard(PreToolUseGuard):
    """The PreToolUse guard of ``checks.py``: a document agent never runs the ticket's full checks (TKT-7).

    Attributes:
        SCRIPT (str): The file name of the done check.
        DOCUMENT_AGENTS (Tuple[str, ...]): The agent types that write documents and never run the full checks.
        NARROWING_OPTIONS (Tuple[str, ...]): The options of ``checks.py`` that run no check.
        SHELLS (Tuple[str, ...]): The shells whose ``-c`` argument is a command line of its own.
        FULL_CHECKS_REASON (str): The refusal of a full run of ``checks.py`` by a document agent.
        reader (BashCommandReader): Reads the simple commands of a command line.
        logger (Logger): Logger instance.

    Notes:
        - **A scribe, doc-writer, explainer or ticket-writer never runs ``checks.py`` without ``--render-plan`` or
          ``--page``.** A full run tests the whole ticket for many minutes, and the verifier runs the checks again
          after every fix round anyway. On 2026-12-24 the ``DOC-PLAN.md`` scribe of T7.05, sent to fix a ``ticket
          refs`` failure that ``ticket_refs.py sync`` fixed in seconds, then ran the whole ``checks.py --ticket
          T7.05`` and spent 10 minutes 12 seconds on it, until its Bash timeout (L-174).
        - The agent type is the payload's ``agent_type``, read after its last ``:`` so that a plugin's agent counts
          too. The main session, the verifier and the runner are left to the other guards.
        - ``checks.py`` counts when it is run: the first word of a simple command, or the word after a ``python``
          interpreter; a mention in a quoted text (an event row, an ``echo``) does not. The ``-c`` argument of a shell
          is read as a command line of its own. A command that cannot be read gives no decision.
    """

    SCRIPT: ClassVar[str] = "checks.py"
    DOCUMENT_AGENTS: ClassVar[Tuple[str, ...]] = ("doc-writer", "explainer", "scribe", "ticket-writer")
    NARROWING_OPTIONS: ClassVar[Tuple[str, ...]] = ("--page", "--render-plan")
    SHELLS: ClassVar[Tuple[str, ...]] = ("bash", "sh", "zsh")
    FULL_CHECKS_REASON: ClassVar[str] = (
        "A document agent never runs the full checks.py. "  # noqa: E501
        "Run only the command that fixes your document, such as ticket_refs.py sync --ticket <ID> for a ticket refs failure or checks.py --ticket <ID> --render-plan for a plan view failure, and the document's own check, such as ticket_refs.py check --ticket <ID>. "  # noqa: E501
        "The verifier runs every check again after the fix (TKT-7)."
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = BashCommandReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, source: JsonTypes.Object, key: str) -> str:
        """Return a string value of an object, or an empty string.

        Args:
            source (JsonTypes.Object): The object.
            key (str): The key.

        Returns:
            str: The value when it is a string, else an empty string.
        """
        value = source.get(key)
        return value if isinstance(value, str) else ""

    def _is_document_agent(self, payload: JsonTypes.Object) -> bool:
        """Tell whether the payload comes from an agent that writes documents.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload.

        Returns:
            bool: True when the part of ``agent_type`` after its last ``:`` is one of ``DOCUMENT_AGENTS``.
        """
        return self._text(payload, "agent_type").rsplit(":", 1)[-1] in self.DOCUMENT_AGENTS

    def _runs_script(self, words: List[str]) -> bool:
        """Tell whether a simple command runs ``checks.py``.

        Args:
            words (List[str]): The words of the simple command.

        Returns:
            bool: True when ``checks.py`` is its first word, or follows a ``python`` interpreter.
        """
        for index, word in enumerate(words):
            if PurePosixPath(word).name != self.SCRIPT:
                continue
            if index == 0 or PurePosixPath(words[index - 1]).name.startswith("python"):
                return True
        return False

    def _full_run(self, segments: List[ShellSegment]) -> bool:
        """Tell whether a command line runs ``checks.py`` without an option that narrows it.

        Args:
            segments (List[ShellSegment]): The simple commands of the command line.

        Returns:
            bool: True when one of them, or the ``-c`` command line of a shell, runs the full checks.
        """
        for segment in segments:
            words = segment.words
            if self._runs_script(words) and not any(option in words for option in self.NARROWING_OPTIONS):
                return True
            if words and PurePosixPath(words[0]).name in self.SHELLS and "-c" in words[:-1]:
                inner = self.reader.segments(words[words.index("-c") + 1])
                if inner and self._full_run(inner):
                    return True
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    def decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
        """Judge one Bash call against the rule that a document agent never runs the full checks.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload Claude Code sends on stdin.

        Returns:
            Optional[PreToolUseDecision]: A ``deny`` decision, or ``None`` to leave the call to the other guards.
        """
        if not isinstance(payload, dict) or self._text(payload, "tool_name") != "Bash":
            return None
        if not self._is_document_agent(payload):
            self.logger.debug("The checks guard leaves a call of another agent to the other guards.")
            return None
        raw_input = payload.get("tool_input")
        command = self._text(raw_input, "command") if isinstance(raw_input, dict) else ""
        segments = self.reader.segments(command)
        if segments and self._full_run(segments):
            self.logger.info("A document agent ran the full checks.py: refused.")
            return PreToolUseDecision("deny", self.FULL_CHECKS_REASON)
        self.logger.debug("The checks guard has no decision.")
        return None
