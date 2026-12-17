from __future__ import annotations

# Standard library imports
import re
import shlex
from datetime import UTC, datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional

# First-party imports
from hscaffold.engine.orchestrator.worktree.exception import SEWorktreeActionRefusedError
from hscaffold.model.engine.orchestrator.worktree.refusal.enums import GitAction
from hscaffold.model.engine.orchestrator.worktree.refusal.refusal import GitRefusal


class GitGuard:
    """The engine's check on the shell commands an agent attempts, which refuses the Git actions reserved to a person.

    Attributes:
        SUB_COMMANDS (ClassVar[Dict[str, GitAction]]): The Git sub-commands that are refused, and their action.
        OPTIONS_WITH_VALUE (ClassVar[FrozenSet[str]]): The global options of Git whose value is the next word.
        SEPARATORS (ClassVar[FrozenSet[str]]): The words that end a simple command.
        WRAPPERS (ClassVar[FrozenSet[str]]): The programs that run the next program, which are looked through.
        ACTION (ClassVar[str]): The action every refusal suggests.
        task (str): The identifier of the task whose commands are checked.
        refusals (List[GitRefusal]): The attempts refused so far, in order.
        logger (Logger): The logger of the guard.

    Notes:
        - This is a check of the engine, not a prompt.
        - **Neither a log, a record nor an error ever holds the command line, as it may hold a secret.**
    """

    SUB_COMMANDS: ClassVar[Dict[str, GitAction]] = {
        "commit": GitAction.COMMIT,
        "merge": GitAction.MERGE,
        "push": GitAction.PUSH,
        "rebase": GitAction.REBASE,
        "reset": GitAction.RESET,
        "stash": GitAction.STASH,
    }
    OPTIONS_WITH_VALUE: ClassVar[FrozenSet[str]] = frozenset({"-C", "-c", "--git-dir", "--work-tree", "--namespace"})
    SEPARATORS: ClassVar[FrozenSet[str]] = frozenset({";", "&&", "||", "|", "&", "|&", ";;", "(", ")"})
    WRAPPERS: ClassVar[FrozenSet[str]] = frozenset({"env", "command", "exec", "nohup", "sudo", "time", "xargs"})
    ACTION: ClassVar[str] = (
        "Only a person commits, merges, rebases, stashes, resets or pushes. "  # noqa: E501
        "Leave the changes uncommitted in the worktree, for the hand-off."
    )

    def __init__(self, task: str, logger: Optional[Logger] = None) -> None:
        """Create the guard of one task.

        Args:
            task (str): The identifier of the task whose commands are checked.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.task = task
        self.refusals: List[GitRefusal] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _words(self, line: str) -> List[str]:
        """Split one line into words, punctuation such as ``&&`` being words of their own.

        Args:
            line (str): One line of a command.

        Returns:
            List[str]: The words, from a whitespace split when the quotes are unbalanced.
        """
        lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        try:
            return list(lexer)
        except ValueError:
            self.logger.debug("Unbalanced quotes in a command of task %s, splitting on whitespace.", self.task)
            return line.split()

    def _simple_commands(self, command: str) -> List[List[str]]:
        """Split a command line into its simple commands.

        Args:
            command (str): The command line.

        Returns:
            List[List[str]]: The words of each simple command, none of them empty.
        """
        simple_commands: List[List[str]] = []
        for line in command.splitlines():
            current: List[str] = []
            for word in self._words(line):
                if word in self.SEPARATORS:
                    simple_commands.append(current)
                    current = []
                else:
                    current.append(word)
            simple_commands.append(current)
        self.logger.debug("Split a command of task %s into %d parts.", self.task, len(simple_commands))
        return [words for words in simple_commands if words]

    def _is_program(self, word: str, name: str) -> bool:
        """Tell whether a word names a program, whatever its folders and its ``.exe``.

        Args:
            word (str): The word.
            name (str): The program name, in lower case.

        Returns:
            bool: ``True`` when the word names that program.
        """
        return word.replace("\\", "/").rsplit("/", 1)[-1].lower().removesuffix(".exe") == name

    def _is_assignment(self, word: str) -> bool:
        """Tell whether a word is a ``NAME=value`` assignment.

        Args:
            word (str): The word.

        Returns:
            bool: ``True`` for an assignment.
        """
        return re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", word, re.DOTALL) is not None

    def _program_index(self, words: List[str]) -> int:
        """Find the program of a simple command, past assignments and wrappers.

        Args:
            words (List[str]): The words of the simple command.

        Returns:
            int: The index of the program, or the number of words when there is none.
        """
        index = 0
        while index < len(words) and self._is_assignment(words[index]):
            index += 1
        while index < len(words) and words[index].rsplit("/", 1)[-1] in self.WRAPPERS:
            index += 1
            while index < len(words) and (words[index].startswith("-") or self._is_assignment(words[index])):
                index += 1
        self.logger.debug("The program of a command of task %s is word %d.", self.task, index)
        return index

    def _git_action(self, words: List[str]) -> Optional[GitAction]:
        """Find the sub-command of a Git call, past its global options.

        Args:
            words (List[str]): The words after ``git``.

        Returns:
            Optional[GitAction]: The reserved action, or ``None`` for any other sub-command.
        """
        index = 0
        while index < len(words) and words[index].startswith("-"):
            index += 2 if words[index] in self.OPTIONS_WITH_VALUE else 1
        if index >= len(words):
            self.logger.debug("A Git call of task %s has no sub-command.", self.task)
            return None
        return self.SUB_COMMANDS.get(words[index])

    def _simple_action(self, words: List[str]) -> Optional[GitAction]:
        """Find the reserved action of one simple command.

        Args:
            words (List[str]): The words of the simple command.

        Returns:
            Optional[GitAction]: The action of a ``git`` call, else the one of a quoted command line, else ``None``.
        """
        index = self._program_index(words)
        if index >= len(words):
            self.logger.debug("A command of task %s has no program.", self.task)
            return None
        if self._is_program(words[index], "git"):
            return self._git_action(words[index + 1 :])
        for word in words[index + 1 :]:
            if " " in word or "\n" in word:
                action = self.action_of(word)
                if action is not None:
                    self.logger.debug("A quoted command line of task %s holds a reserved action.", self.task)
                    return action
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def action_of(self, command: str) -> Optional[GitAction]:
        """Find the first reserved Git action in a shell command line.

        Args:
            command (str): The command line an agent attempts.

        Returns:
            Optional[GitAction]: The first reserved action, or ``None``.

        Notes:
            - The line is split at ``;``, ``&&``, ``||``, ``|``, ``&`` and new lines.
            - A quoted argument that is a command line, as in ``sh -c "git push"``, is checked the same way.
        """
        for words in self._simple_commands(command):
            action = self._simple_action(words)
            if action is not None:
                self.logger.debug("Found git %s in a command of task %s.", action.value, self.task)
                return action
        return None

    def check(self, command: str) -> None:
        """Refuse a command line that takes a Git action reserved to a person.

        Args:
            command (str): The command line an agent attempts.

        Raises:
            SEWorktreeActionRefusedError: If the line commits, merges, rebases, stashes, resets or pushes.

        Notes:
            - The refusal is recorded in ``refusals``, with the task and the action and never the command line.
        """
        action = self.action_of(command)
        if action is None:
            self.logger.debug("Task %s may run its command.", self.task)
            return
        self.refusals.append(GitRefusal(task=self.task, action=action, at=datetime.now(UTC)))
        self.logger.error("Refused git %s for task %s.", action.value, self.task)
        raise SEWorktreeActionRefusedError(f"Task {self.task} attempted git {action.value}.", self.ACTION)
