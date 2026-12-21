from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple


class CheckCommand:
    """The reader that tells which check, if any, a shell command runs.

    Attributes:
        TOOLS (ClassVar[Dict[str, str]]): The words that name a check, to the id of its tool.
        BUILDERS (ClassVar[Tuple[str, ...]]): The programs whose ``build`` sub-command is a build.
        BUILD (ClassVar[str]): The id given to a build.
        SEPARATORS (ClassVar[str]): The pattern that splits a command line into commands.
        logger (Logger): The logger of the reader.

    Notes:
        - A runner (``uv run``, ``poetry run``, an interpreter's ``-m``, ``npx``, ``pnpm``, ``pnpm exec``, ``yarn``,
          ``npm run``) and the path of a word are taken off before the word is looked up.
        - The command is only read as text and never run.
    """

    TOOLS: ClassVar[Dict[str, str]] = {
        "ruff": "ruff",
        "mypy": "mypy",
        "pytest": "pytest",
        "eslint": "eslint",
        "prettier": "prettier",
        "tsc": "tsc",
        "black": "black",
        "flake8": "flake8",
        "pylint": "pylint",
        "isort": "isort",
        "jest": "jest",
        "vitest": "vitest",
        "playwright": "playwright",
        "reuse": "reuse",
    }
    BUILDERS: ClassVar[Tuple[str, ...]] = ("npm", "pnpm", "yarn", "uv", "docker", "cargo", "go")
    BUILD: ClassVar[str] = "build"
    SEPARATORS: ClassVar[str] = r"&&|\|\||;|\|"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger of the reader.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _base(self, word: str) -> str:
        """Take the path off a word.

        Args:
            word (str): One word of a command.

        Returns:
            str: The last part of the word's path.
        """
        return word.rsplit("/", 1)[-1]

    def _is_build(self, words: List[str]) -> bool:
        """Tell whether a command is a builder's build.

        Args:
            words (List[str]): The words of one command.

        Returns:
            bool: True for ``<builder> build`` and ``<builder> run build``.
        """
        if not words or self._base(words[0]) not in self.BUILDERS:
            return False
        rest = words[1:]
        built = rest[:1] == [self.BUILD] or rest[:2] == ["run", self.BUILD]
        self.logger.debug("The command is a build: %s.", built)
        return built

    def _runner_length(self, words: List[str]) -> int:
        """Count the words of the runner a command starts with.

        Args:
            words (List[str]): The words of one command.

        Returns:
            int: How many words to drop, 0 when no runner starts the command.
        """
        first = self._base(words[0])
        second = words[1] if len(words) > 1 else ""
        self.logger.debug("Looking for a runner before %s.", first)
        if first in ("uv", "poetry") and second == "run":
            return 2
        if second == "-m":
            return 2
        if first in ("pnpm", "npm") and second in ("exec", "run"):
            return 2
        if first in ("npx", "pnpm", "yarn"):
            return 1
        return 0

    def _tool_of(self, command: str) -> Optional[str]:
        """Find the tool of one command, without any separator in it.

        Args:
            command (str): One command.

        Returns:
            Optional[str]: The tool id, ``build`` for a build, or ``None``.
        """
        self.logger.debug("Looking for the tool of a command of %d characters.", len(command))
        words = [word for word in command.split() if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=\S*", word)]
        if self._is_build(words):
            return self.BUILD
        while words:
            length = self._runner_length(words)
            if length == 0:
                break
            words = words[length:]
            while words and words[0].startswith("-"):
                words = words[1:]
            if self._is_build(words):
                return self.BUILD
        if not words:
            return None
        return self.TOOLS.get(self._base(words[0]))

    ############################
    # Publicly Exposed Methods #
    ############################

    def tool(self, command: str) -> Optional[str]:
        """Find the check a command runs.

        Args:
            command (str): The command line, which may chain several commands.

        Returns:
            Optional[str]: The id of the tool of the first command that runs a check, ``build`` for a build, or
                ``None`` when it runs no check.
        """
        for part in re.split(self.SEPARATORS, command):
            found = self._tool_of(part)
            if found:
                self.logger.debug("The command runs the tool %s.", found)
                return found
        self.logger.debug("The command runs no check.")
        return None
