from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.module.rule.hook.guard.role.role import GuardRoleHook
from hscaffold.module.rule.hook.guard.shell.shell import ShellCommandReader


class ReservedOperationReader:
    """Find, among the simple commands of a shell line, an operation reserved to a person.

    Attributes:
        RESERVED_COMMANDS (ClassVar[Tuple[Tuple[str, ...], ...]]): The reserved commands, as their words.
        VALUED_OPTIONS (ClassVar[Tuple[str, ...]]): The global options that take a value, those of the role guard.
        PROTECTED_LABELS (ClassVar[Tuple[str, ...]]): The labels only a person removes.
        LABEL_TARGETS (ClassVar[Tuple[Tuple[str, str], ...]]): The commands whose ``edit`` removes a label.
        logger (Logger): The logger of the reader.

    Notes:
        - **The text of a command is never logged**, only that an operation was found.
    """

    RESERVED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]] = (
        ("gh", "pr", "merge"),
        ("gh", "pr", "ready"),
        ("gh", "project", "item-edit"),
        ("gh", "label", "delete"),
        ("gh", "workflow", "run"),
        ("gh", "release", "create"),
        ("glab", "mr", "merge"),
        ("hscaffold", "release"),
        ("hscaffold", "ticket", "approve"),
    )
    VALUED_OPTIONS: ClassVar[Tuple[str, ...]] = GuardRoleHook.VALUED_OPTIONS
    PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ("needs-maintainer-approval",)
    LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (("gh", "pr"), ("gh", "issue"))

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _program_words(self, words: List[str]) -> List[str]:
        """Drop the variable settings that start a simple command.

        Args:
            words (List[str]): The words of the simple command.

        Returns:
            List[str]: The words from the program on.
        """
        start = 0
        while start < len(words) and ShellCommandReader.SETTING.match(words[start]):
            start += 1
        self.logger.debug("Skipped %d settings.", start)
        return words[start:]

    def _positionals(self, words: List[str]) -> List[str]:
        """Read a command as its program base name and its positional words.

        Args:
            words (List[str]): The words of the command, the program first.

        Returns:
            List[str]: The program's base name in lower case without ``.exe``, then the words that are no option and
            no value of an option that takes one.
        """
        if not words:
            return []
        positionals = [Path(words[0].replace("\\", "/")).name.lower().removesuffix(".exe")]
        index = 1
        while index < len(words):
            word = words[index]
            index += 1
            if word in self.VALUED_OPTIONS:
                index += 1
            elif not word.startswith("-") or word == "-":
                positionals.append(word)
        self.logger.debug("Read %d positional words.", len(positionals))
        return positionals

    def _removed_label(self, words: List[str]) -> Optional[str]:
        """Find the protected label that the ``--remove-label`` options of a command name.

        Args:
            words (List[str]): The words of the command, the program first.

        Returns:
            Optional[str]: The protected label, in lower case, or ``None`` when the options name none.
        """
        for index, word in enumerate(words):
            name, separator, value = word.partition("=")
            if name != "--remove-label":
                continue
            if not separator:
                value = "".join(words[index + 1 : index + 2])
            for label in value.split(","):
                if label.strip().lower() in self.PROTECTED_LABELS:
                    self.logger.debug("A command removes a protected label.")
                    return label.strip().lower()
        self.logger.debug("A command removes no protected label.")
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, commands: List[List[str]]) -> Optional[str]:
        """Find the first operation reserved to a person.

        Args:
            commands (List[List[str]]): The words of each simple command, as ``ShellCommandReader.commands`` gives
                them.

        Returns:
            Optional[str]: The words of the reserved command joined by a space, or the removal of a protected label,
            or ``None`` when no command holds a reserved operation.
        """
        for words in commands:
            rest = self._program_words(words)
            positionals = self._positionals(rest)
            for reserved in self.RESERVED_COMMANDS:
                if tuple(positionals[: len(reserved)]) == reserved:
                    self.logger.debug("A command is reserved to a person.")
                    return " ".join(reserved)
            if tuple(positionals[:2]) in self.LABEL_TARGETS and positionals[2:3] == ["edit"]:
                label = self._removed_label(rest)
                if label:
                    return f"remove the label {label}"
        self.logger.debug("No command is reserved to a person.")
        return None
