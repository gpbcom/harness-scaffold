from __future__ import annotations

# Standard library imports
import json
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.hooks.pre_tool_use_guard import PreToolUseGuard
from bootstrap_harness.hooks.role_guard.refused_command_judge import RefusedCommandJudge
from bootstrap_harness.hooks.role_guard.role_command_words import RoleCommandWords
from bootstrap_harness.hooks.shell.bash_command_reader import BashCommandReader
from bootstrap_harness.models.json_types import JsonTypes


class RoleGuard(PreToolUseGuard):
    """The PreToolUse guard of the CI mode: each agent role holds only its rights (BR-F25-05, D435, E-F25-20).

    Attributes:
        ROLE_VARIABLE (str): The environment variable that names the role when the agent type names none.
        FILE_TOOLS (Tuple[str, ...]): The tools that change a file.
        SUBSTITUTIONS (Tuple[str, ...]): The command and process substitutions a listed command may not hold.
        BR_SUFFIX (str): The rule every refusal of BR-F25-05 ends with.
        UNREADABLE_ROLES (str): The refusal when the roles file cannot be read.
        UNKNOWN_ROLE (str): The refusal when no role is known for the agent.
        roles_path (Path): The roles file, ``.claude/roles.json``.
        reader (BashCommandReader): Reads the command line.
        words (RoleCommandWords): Reads the words of a simple command.
        judge (RefusedCommandJudge): Judges a simple command against BR-F25-05.
        logger (Logger): Logger instance.

    Notes:
        - The role of the agent is the record of the roles file whose ``agents`` hold the payload's ``agent_type``,
          else the one named by ``HS_AGENT_ROLE`` (E-F25-20). **A missing or unknown role, or an unreadable roles
          file, refuses the call.**
        - In this order, it then refuses: for every role, a command that merges, marks a pull request ready, moves
          a project card, removes the ``needs-maintainer-approval`` label, deploys or starts a workflow or a release
          (BR-F25-05, D437); a tool the role's record does not list (D435, UC-F25-31); a file change by a role that
          does not write (the Code Reviewer, E-F25-20); for a role with a ``bash`` list, a command that does not start
          with a listed prefix, or that redirects or tees its output.
    """

    ROLE_VARIABLE: ClassVar[str] = "HS_AGENT_ROLE"
    FILE_TOOLS: ClassVar[Tuple[str, ...]] = ("Edit", "Write", "MultiEdit", "NotebookEdit")
    SUBSTITUTIONS: ClassVar[Tuple[str, ...]] = ("$(", "`", "<(", ">(")
    BR_SUFFIX: ClassVar[str] = (
        "BR-F25-05: an agent never merges, marks a pull request ready, removes the approval label or deploys."
    )
    UNREADABLE_ROLES: ClassVar[str] = (
        "The roles file .claude/roles.json cannot be read, so the call is refused. "
        "Fix it and set HS_AGENT_ROLE to a role of E-F25-20."
    )
    UNKNOWN_ROLE: ClassVar[str] = (
        "No role is known for this agent, so the call is refused. Set HS_AGENT_ROLE to the name of a role of E-F25-20."
    )

    def __init__(
        self,
        roles_path: Path,
        reader: Optional[BashCommandReader] = None,
        words: Optional[RoleCommandWords] = None,
        judge: Optional[RefusedCommandJudge] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the guard.

        Args:
            roles_path (Path): The roles file, ``.claude/roles.json``.
            reader (Optional[BashCommandReader]): Reads the command line. Defaults to a new one.
            words (Optional[RoleCommandWords]): Reads the words of a simple command. Defaults to a new one.
            judge (Optional[RefusedCommandJudge]): Judges a simple command. Defaults to one on ``reader`` and
                ``words``.
            logger (Optional[Logger]): Logger instance.
        """
        self.roles_path = roles_path
        self.reader = reader if reader else BashCommandReader()
        self.words = words if words else RoleCommandWords()
        self.judge = judge if judge else RefusedCommandJudge(self.reader, self.words)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _writes_output(self, words: List[str]) -> bool:
        """Tell whether a simple command redirects its output, tees it or has an ``--output`` option.

        Args:
            words (List[str]): The words of the command.

        Returns:
            bool: ``True`` when it writes its output somewhere.
        """
        for word in words:
            redirection = set(word) <= set(BashCommandReader.SEPARATORS + "<>") and ">" in word
            if word == "tee" or word.startswith("--output") or redirection:
                self.logger.debug("A simple command writes its output.")
                return True
        return False

    def _starts_with_prefix(self, words: List[str], prefixes: List[str]) -> bool:
        """Tell whether a simple command starts with the words of one of the listed prefixes.

        Args:
            words (List[str]): The words of the command.
            prefixes (List[str]): The prefixes the role may run.

        Returns:
            bool: ``True`` when one prefix matches.
        """
        return any(words[: len(prefix.split())] == prefix.split() for prefix in prefixes)

    def _decide_bash(self, command: str, role: JsonTypes.Object) -> str:
        """Return the reason BR-F25-05 refuses a Bash command, for every role.

        Args:
            command (str): The command line.
            role (JsonTypes.Object): The role's record.

        Returns:
            str: The reason, or an empty string when no simple command of it is refused.
        """
        name = str(role.get("name"))
        segments = self.reader.segments(command)
        if segments is None:
            self.logger.info("The Bash command cannot be read: it is refused.")
            return f"The Bash command cannot be read, so it is refused. {self.BR_SUFFIX}"
        for segment in segments:
            found = self.judge.refused_command(segment.words)
            if found:
                self.logger.info("A simple command is refused to the role %s.", name)
                return f"Role {name} cannot {found}. {self.BR_SUFFIX}"
        self.logger.debug("No simple command is refused to the role %s.", name)
        return ""

    def _find_role(self, payload: JsonTypes.Object) -> Optional[JsonTypes.Object]:
        """Return the role of the payload's agent type, else the one named by ``HS_AGENT_ROLE``.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload.

        Returns:
            Optional[JsonTypes.Object]: The role's record, or ``None`` when no role is known.
        """
        roles: List[JsonTypes.Object] = json.loads(self.roles_path.read_text(encoding="utf-8"))["roles"]
        agent_type = payload.get("agent_type")
        wanted = os.environ.get(self.ROLE_VARIABLE)
        for role in roles:
            agents = role.get("agents")
            if agent_type and isinstance(agents, list) and agent_type in agents:
                return role
        for role in roles:
            if wanted and role.get("name") == wanted:
                return role
        self.logger.debug("No role is known for the agent type.")
        return None

    def _bash_prefix_reason(self, name: str, command: str, prefixes: List[JsonTypes.Value]) -> str:
        """Return the reason a role with a ``bash`` list may not run a command.

        Args:
            name (str): The name of the role.
            command (str): The command line.
            prefixes (List[JsonTypes.Value]): The prefixes the role's record lists.

        Returns:
            str: The reason, or an empty string when every simple command starts with a listed prefix.
        """
        listed = [str(prefix) for prefix in prefixes]
        self.logger.debug("The role %s may run %d command prefixes.", name, len(listed))
        if any(marker in command for marker in self.SUBSTITUTIONS):
            return (
                f"Role {name} may only run commands that start with one of {', '.join(listed)}, "
                "with no command or process substitution (E-F25-20, UC-F25-31)."
            )
        for segment in self.reader.segments(command) or []:
            simple = self.words.without_assignments(segment.words)
            wrapped = bool(simple) and (os.path.basename(simple[0]) in RoleCommandWords.WRAPPERS or simple[0] == "eval")
            if wrapped or not self._starts_with_prefix(simple, listed) or self._writes_output(simple):
                return (
                    f"Role {name} may only run commands that start with one of {', '.join(listed)}, "
                    "and none that writes (E-F25-20, UC-F25-31)."
                )
        return ""

    def _reason(self, payload: JsonTypes.Object) -> str:
        """Return the reason a tool call is refused.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload.

        Returns:
            str: The reason, or an empty string to let the call run.
        """
        try:
            role = self._find_role(payload)
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.logger.info("The roles file cannot be read (%s).", type(error).__name__)
            return self.UNREADABLE_ROLES
        if role is None:
            return self.UNKNOWN_ROLE
        name = str(role.get("name"))
        tool = str(payload.get("tool_name", ""))
        tool_input = payload.get("tool_input")
        command = str(tool_input.get("command", "")) if isinstance(tool_input, dict) else ""
        if tool == "Bash":
            reason = self._decide_bash(command, role)
            if reason:
                return reason
        tools = role.get("tools")
        if not isinstance(tools, list) or tool not in tools:
            return f"Role {name} has no tool {tool}, so the call is refused (E-F25-20, D435)."
        if tool in self.FILE_TOOLS and not role.get("writes"):
            return f"Role {name} cannot change a file, so the call is refused (E-F25-20)."
        prefixes = role.get("bash")
        if tool == "Bash" and isinstance(prefixes, list):
            return self._bash_prefix_reason(name, command, prefixes)
        return ""

    ############################
    # Publicly Exposed Methods #
    ############################

    def decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
        """Judge one tool call of an agent in the CI mode.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload: ``tool_name``, ``tool_input`` and ``agent_type``.

        Returns:
            Optional[PreToolUseDecision]: A ``deny`` decision, or ``None`` when the role allows the call.
        """
        reason = self._reason(payload)
        if not reason:
            return None
        self.logger.info("Refused a %s call of an agent in the CI mode.", payload.get("tool_name", ""))
        return PreToolUseDecision("deny", reason)
