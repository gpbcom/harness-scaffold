from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple


class RoleCommandWords:
    """The reading of one simple command's words that the role guard judges: its program and its positionals.

    Attributes:
        ASSIGNMENT (re.Pattern[str]): A leading ``NAME=value`` word.
        WRAPPERS (Tuple[str, ...]): The programs that run another one (``env``, ``timeout``...).
        WRAPPER_VALUE_OPTIONS (Dict[str, Set[str]]): For each wrapper, its options that take a value.
        UNWRAP_LIMIT (int): How many wrappers in a row are read through, at most.
        logger (Logger): Logger instance.
    """

    ASSIGNMENT: ClassVar[re.Pattern[str]] = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
    WRAPPERS: ClassVar[Tuple[str, ...]] = ("env", "command", "nohup", "timeout", "nice", "xargs")
    WRAPPER_VALUE_OPTIONS: ClassVar[Dict[str, Set[str]]] = {
        "env": {"-u", "-C", "-S"},
        "timeout": {"-s", "-k", "--signal", "--kill-after"},
        "nice": {"-n", "--adjustment"},
        "xargs": {"-n", "-I", "-P", "-L", "-d", "-E", "-s", "-a"},
    }
    UNWRAP_LIMIT: ClassVar[int] = 10

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader of the words.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _after_wrapper(self, words: List[str]) -> List[str]:
        """Return the words of a wrapper command (``env``, ``timeout``...) that follow its own options and duration.

        Args:
            words (List[str]): The words, the wrapper first.

        Returns:
            List[str]: The command the wrapper runs.
        """
        wrapper = words[0]
        valued = self.WRAPPER_VALUE_OPTIONS.get(wrapper, set())
        index = 1
        while index < len(words) and (words[index].startswith("-") or self.ASSIGNMENT.match(words[index])):
            index += 2 if words[index] in valued else 1
        if wrapper == "timeout" and index < len(words):
            index += 1
        self.logger.debug("The wrapper %s runs the command from the word %d.", wrapper, index)
        return words[index:]

    ############################
    # Publicly Exposed Methods #
    ############################

    def without_assignments(self, words: List[str]) -> List[str]:
        """Return the words of a simple command without its leading ``NAME=value`` assignments, nothing else removed.

        Args:
            words (List[str]): The words of the command.

        Returns:
            List[str]: The words from the program on.
        """
        index = 0
        while index < len(words) and self.ASSIGNMENT.match(words[index]):
            index += 1
        self.logger.debug("Skipped %d assignments.", index)
        return words[index:]

    def command_words(self, words: List[str]) -> List[str]:
        """Return the words of a simple command without its assignments and wrappers, its program by name.

        Args:
            words (List[str]): The words of the command.

        Returns:
            List[str]: The words of the command really run, its program without its folder.
        """
        rest = list(words)
        for _ in range(self.UNWRAP_LIMIT):
            rest = self.without_assignments(rest)
            if not rest:
                return rest
            rest = [os.path.basename(rest[0]), *rest[1:]]
            if rest[0] not in self.WRAPPERS:
                return rest
            rest = self._after_wrapper(rest)
        self.logger.debug("The command is wrapped more than %d times.", self.UNWRAP_LIMIT)
        return rest

    def positionals(self, words: List[str]) -> List[str]:
        """Return the words after the program that are not options, skipping the value of ``-C`` and ``-c``.

        Args:
            words (List[str]): The words of the command, its program first.

        Returns:
            List[str]: The positional words.
        """
        found: List[str] = []
        skip = False
        for word in words[1:]:
            if skip:
                skip = False
            elif word in ("-C", "-c"):
                skip = True
            elif not word.startswith("-"):
                found.append(word)
        self.logger.debug("The command has %d positional words.", len(found))
        return found
