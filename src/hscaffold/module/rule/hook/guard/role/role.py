from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Mapping, Optional, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookMode, HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.guard import GuardHook
from hscaffold.module.rule.hook.guard.shell.shell import ShellCommandReader


class GuardRoleHook(GuardHook):
    """The guard of the CI: an agent role uses only the tools and commands its list holds.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        MODULE (ClassVar[str]): The module that switches the hook.
        ROLE_SETTING (ClassVar[str]): The environment variable that names the role of the agent.
        DENIED_COMMANDS (ClassVar[Tuple[Tuple[str, ...], ...]]): The commands reserved to a person, as their words.
        VALUED_OPTIONS (ClassVar[Tuple[str, ...]]): The global options of the denied programs that take a value.
        RULE_ROLES (ClassVar[str]): The rule of the role lists.
        RULE_DENIED (ClassVar[str]): The rule of the commands reserved to a person.
        PROTECTED_LABELS (ClassVar[Tuple[str, ...]]): The labels only a person removes.
        LABEL_TARGETS (ClassVar[Tuple[Tuple[str, str], ...]]): The commands whose ``edit`` removes a label.
        environment (Mapping[str, str]): The environment the role is read from.
        reader (ShellCommandReader): Reads a command as its simple commands.
        config_file (HarnessConfigFile): Reads ``harness.yaml``.
        logger (Logger): The logger of the guard.

    Notes:
        - **Refused too**: no role, an unknown role, no ``ci-roles``, an unusable ``harness.yaml``, no tool name and a
          command the reader cannot read.
        - **No text of a command and no value of the environment but the role is in a message or a log.**
    """

    NAME: ClassVar[HookName] = HookName.GUARD_ROLE
    MODULE: ClassVar[str] = "tickets"
    ROLE_SETTING: ClassVar[str] = "HSCAFFOLD_AGENT_ROLE"
    DENIED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]] = (
        ("gh", "pr", "merge"),
        ("gh", "pr", "ready"),
        ("gh", "project", "item-edit"),
        ("gh", "label", "delete"),
        ("gh", "workflow", "run"),
        ("gh", "release", "create"),
        ("kubectl", "apply"),
        ("kubectl", "delete"),
        ("helm", "upgrade"),
        ("helm", "uninstall"),
        ("terraform", "apply"),
        ("terraform", "destroy"),
    )
    VALUED_OPTIONS: ClassVar[Tuple[str, ...]] = (
        "-R",
        "--repo",
        "-n",
        "--namespace",
        "--context",
        "--kube-context",
        "--kubeconfig",
        "--cluster",
        "--user",
        "-s",
        "--server",
        "--hostname",
        "--as",
        "-C",
    )
    RULE_ROLES: ClassVar[str] = "REQ-T13-05"
    RULE_DENIED: ClassVar[str] = "REQ-T08-04"
    PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ("needs-maintainer-approval",)
    LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (("gh", "pr"), ("gh", "issue"))

    def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            environment (Optional[Mapping[str, str]]): The environment to read the role from, ``os.environ`` by
                default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.environment = environment if environment is not None else os.environ
        self.reader = ShellCommandReader()
        self.config_file = HarnessConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse_role(self, what: str, allowed: str) -> HookDecision:
        """Refuse a call under the rule of the role lists.

        Args:
            what (str): What was refused.
            allowed (str): What is allowed instead.

        Returns:
            HookDecision: The refusal.
        """
        return self._refusal(what, self.RULE_ROLES, allowed)

    def _positionals(self, words: List[str]) -> List[str]:
        """Read a simple command as its program base name and its positional words.

        Args:
            words (List[str]): The words of the simple command, after its settings.

        Returns:
            List[str]: The program's base name in lower case without ``.exe``, then the words that are no option and
            no value of an option that takes one.
        """
        if not words:
            return []
        program = Path(words[0]).name.lower()
        if program.endswith(".exe"):
            program = program[: -len(".exe")]
        positionals = [program]
        index = 1
        while index < len(words):
            word = words[index]
            index += 1
            if word.startswith("-") and word != "-":
                if "=" not in word and word in self.VALUED_OPTIONS:
                    index += 1
            else:
                positionals.append(word)
        self.logger.debug("Read %d positional words.", len(positionals))
        return positionals

    def _after_settings(self, words: List[str]) -> List[str]:
        """Drop the variable settings that start a simple command.

        Args:
            words (List[str]): The words of the simple command.

        Returns:
            List[str]: The words from the program on.
        """
        start = 0
        while start < len(words) and self.reader.SETTING.match(words[start]):
            start += 1
        self.logger.debug("Skipped %d settings.", start)
        return words[start:]

    def _denied(self, commands: List[List[str]]) -> Optional[Tuple[str, ...]]:
        """Find the first simple command reserved to a person.

        Args:
            commands (List[List[str]]): The words of each simple command.

        Returns:
            Optional[Tuple[str, ...]]: The words of the denied command it starts with, or ``None``.
        """
        for words in commands:
            positionals = self._positionals(self._after_settings(words))
            for denied in self.DENIED_COMMANDS:
                if tuple(positionals[: len(denied)]) == denied:
                    self.logger.debug("A simple command is reserved to a person.")
                    return denied
        return None

    def _label_removal(self, commands: List[List[str]]) -> Optional[str]:
        """Find the first protected label that a simple command removes.

        Args:
            commands (List[List[str]]): The words of each simple command.

        Returns:
            Optional[str]: The protected label a ``gh pr edit`` or ``gh issue edit`` removes, or ``None``.
        """
        option = "--remove-label"
        for words in commands:
            rest = self._after_settings(words)
            positionals = self._positionals(rest)
            if tuple(positionals[:2]) not in self.LABEL_TARGETS or positionals[2:3] != ["edit"]:
                continue
            for index, word in enumerate(rest):
                name, separator, value = word.partition("=")
                if name != option:
                    continue
                if not separator:
                    value = "".join(rest[index + 1 : index + 2])
                for label in value.split(","):
                    if label.strip().lower() in self.PROTECTED_LABELS:
                        self.logger.debug("A simple command removes a protected label.")
                        return label.strip().lower()
        return None

    def _prefixes(self, entries: List[str], tool: str) -> Optional[List[List[str]]]:
        """Read the entries of a role for one tool.

        Args:
            entries (List[str]): The tool entries of the role.
            tool (str): The tool of the event.

        Returns:
            Optional[List[List[str]]]: ``None`` when the whole tool is allowed, else the words of each prefix.
        """
        prefixes: List[List[str]] = []
        for entry in entries:
            if entry == tool:
                return None
            if entry.startswith(tool + "(") and entry.endswith(")"):
                words = entry[len(tool) + 1 : -1].split()
                if words:
                    prefixes.append(words)
        self.logger.debug("The tool has %d command prefixes.", len(prefixes))
        return prefixes

    def _starts_with(self, words: List[str], prefixes: List[List[str]]) -> bool:
        """Tell whether a simple command starts with the words of one prefix.

        Args:
            words (List[str]): The words of the simple command.
            prefixes (List[List[str]]): The prefixes the role allows.

        Returns:
            bool: ``True`` when one prefix matches.
        """
        return any(words[: len(prefix)] == prefix for prefix in prefixes)

    def _roles(self, folder: str) -> Optional[Dict[str, List[str]]]:
        """Read the ``ci-roles`` of the project's ``harness.yaml``.

        Args:
            folder (str): The folder the event came from.

        Returns:
            Optional[Dict[str, List[str]]]: The roles, or ``None`` when the file is unusable or holds none.
        """
        path = self._project_root(folder) / self.CONFIG_FILE
        try:
            data = self.config_file.read_data(path)
            section = data.get("orchestrator") if isinstance(data, dict) else None
            orchestrator = OrchestratorConfig.model_validate(section) if section is not None else None
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.info("The harness file cannot be used (%s).", type(error).__name__)
            return None
        if orchestrator is None or orchestrator.ci_roles is None:
            self.logger.info("The harness file holds no ci-roles.")
            return None
        return {entry.key: list(entry.values) for entry in orchestrator.ci_roles}

    def _judge(self, role: str, tool: str, entries: List[str], command: Optional[str]) -> HookDecision:
        """Judge one call of a known role.

        Args:
            role (str): The role of the agent.
            tool (str): The tool of the event.
            entries (List[str]): The tool entries of the role.
            command (Optional[str]): The command of the event, if any.

        Returns:
            HookDecision: The verdict.
        """
        commands: Optional[List[List[str]]] = None
        if command is not None:
            commands = self.reader.commands(command)
            if commands is None:
                self.logger.info("The command of the role %s cannot be read.", role)
                return self._refuse_role(
                    f"The role {role} sent a {tool} command that cannot be read.", "A command the shell reader reads."
                )
            denied = self._denied(commands)
            if denied:
                words = " ".join(denied)
                return self._refusal(
                    f"The role {role} cannot run {words} with the tool {tool}.",
                    self.RULE_DENIED,
                    "A person runs it.",
                )
            label = self._label_removal(commands)
            if label:
                self.logger.info("The role %s may not remove the label %s.", role, label)
                return self._refusal(
                    f"The role {role} cannot remove the label {label} with the tool {tool}.",
                    self.RULE_DENIED,
                    "A person removes it.",
                )
        prefixes = self._prefixes(entries, tool)
        if prefixes is None:
            self.logger.debug("The role %s may use the whole tool %s.", role, tool)
            return self._allowed()
        allowed = f"The tools of the role {role} in ci-roles of harness.yaml."
        if not prefixes or commands is None or not commands:
            self.logger.info("The role %s may not use the tool %s here.", role, tool)
            return self._refuse_role(f"The role {role} has no use of the tool {tool} here.", allowed)
        if all(self._starts_with(words, prefixes) for words in commands):
            self.logger.debug("Every simple command starts with a prefix of the role %s.", role)
            return self._allowed()
        self.logger.info("A simple command is outside the prefixes of the role %s.", role)
        return self._refuse_role(f"The role {role} may not run this command with the tool {tool}.", allowed)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Decide whether the role of the agent may use the tool of an event.

        Args:
            event (HookEvent): The event the tool sent, with its mode, tool name, command and folder.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``.

        Returns:
            HookDecision: The allowance, or a refusal naming the rule, the role and the tool.
        """
        if event.mode == HookMode.LOCAL:
            self.logger.debug("The local mode allows every tool.")
            return self._allowed()
        role = self.environment.get(self.ROLE_SETTING)
        if not role:
            self.logger.info("No role is set.")
            return self._refuse_role(
                f"No role is set in {self.ROLE_SETTING}, so the call is refused.",
                f"A role of ci-roles in {self.ROLE_SETTING}.",
            )
        roles = self._roles(event.cwd)
        if roles is None:
            return self._refuse_role(
                f"The ci-roles of harness.yaml cannot be read, so the call of the role {role} is refused.",
                "A harness.yaml with its orchestrator ci-roles.",
            )
        if role not in roles:
            self.logger.info("The role %s is not in ci-roles.", role)
            return self._refuse_role(
                f"The role {role} is not in ci-roles, so the call is refused.", "A role of ci-roles of harness.yaml."
            )
        if not event.tool_name:
            self.logger.info("The event of the role %s names no tool.", role)
            return self._refuse_role(f"The call of the role {role} names no tool.", "A call that names its tool.")
        return self._judge(role, event.tool_name, roles[role], event.command)
