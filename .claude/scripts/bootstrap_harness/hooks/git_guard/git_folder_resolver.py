from __future__ import annotations

# Standard library imports
import re
import shlex
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.shell.bash_command_reader import BashCommandReader


class GitFolderResolver:
    """The folder that the first git write of a Bash command runs in: its ``git -C``, else the last ``cd`` before it.

    Attributes:
        ASSIGNMENT (re.Pattern[str]): A ``NAME=value`` word.
        VARIABLE (re.Pattern[str]): A ``$NAME`` or ``${NAME}`` reference.
        WRITES (re.Pattern[str]): A git command that writes history: commit, merge, rebase, reset, stash, push,
            cherry-pick or revert.
        PR_MERGE (re.Pattern[str]): A ``gh pr merge``.
        reader (BashCommandReader): Reads the command line.
        logger (Logger): Logger instance.

    Notes:
        - Variables assigned earlier in the command (``W=<path> && git -C $W commit``) are expanded.
        - **A folder that cannot be resolved (an unknown variable, a path that does not exist, a command that cannot
          be read) leaves the folder unchanged**, so that a write is never judged on a branch the guard could not see.
        - **A ``cd`` or an assignment in a subshell ``( ... )`` holds for the rest of that subshell only**, nested ones
          included: ``(cd <worktree> && git commit)`` is judged in the worktree, and ``(cd <worktree>) && git commit``
          in the folder the session's shell is in. A command whose subshells the reader cannot tell apart is read as
          the session's shell, where a ``(cd`` is no ``cd``.
    """

    ASSIGNMENT: ClassVar[re.Pattern[str]] = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", re.DOTALL)
    VARIABLE: ClassVar[re.Pattern[str]] = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)")
    WRITES: ClassVar[re.Pattern[str]] = re.compile(
        r"\bgit\s+(?:-C\s+\S+\s+|-c\s+\S+\s+)*(commit|merge|rebase|reset|stash|push|cherry-pick|revert)\b(?!-)"
    )
    PR_MERGE: ClassVar[re.Pattern[str]] = re.compile(r"\bgh\s+pr\s+merge\b")

    def __init__(self, reader: Optional[BashCommandReader] = None, logger: Optional[Logger] = None) -> None:
        """Create the resolver.

        Args:
            reader (Optional[BashCommandReader]): Reads the command line. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = reader if reader else BashCommandReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _expand_variables(self, word: str, variables: Dict[str, Optional[str]]) -> Optional[str]:
        """Return a word with the variables assigned earlier in the command expanded, or ``None`` if one is unknown.

        Args:
            word (str): The word.
            variables (Dict[str, Optional[str]]): The variables the command assigned so far, ``None`` when unknown.

        Returns:
            Optional[str]: The expanded word, or ``None``.

        Notes:
            Only ``$NAME`` and ``${NAME}`` of a variable the command itself assigned are expanded: a variable of the
            environment, a special one (``$1``, ``$?``) or a command substitution is unknown.
        """
        if "`" in word:
            self.logger.debug("A word holds a command substitution: it is unknown.")
            return None
        parts: List[str] = []
        last = 0
        for match in self.VARIABLE.finditer(word):
            value = variables.get(match.group(1) or match.group(2))
            if value is None or "$" in word[last : match.start()]:
                self.logger.debug("A word holds a variable the command did not assign: it is unknown.")
                return None
            parts += [word[last : match.start()], value]
            last = match.end()
        if "$" in word[last:]:
            self.logger.debug("A word holds a variable the guard cannot expand: it is unknown.")
            return None
        return "".join([*parts, word[last:]])

    def _assign(self, words: List[str], variables: Dict[str, Optional[str]]) -> None:
        """Record the variables a command assigns for the rest of the command line: ``NAME=value`` or ``export``.

        Args:
            words (List[str]): The words of one simple command.
            variables (Dict[str, Optional[str]]): The variables assigned so far, updated in place.

        Notes:
            An assignment the guard cannot follow (a value it cannot expand, ``NAME=value command`` that sets it for
            one command only) makes the variable unknown, so that a later ``git -C $NAME`` keeps the session's folder.
        """
        names = words[1:] if words[0] == "export" else words
        assignments = [self.ASSIGNMENT.match(word) for word in names]
        persistent = all(assignments)
        for match in assignments:
            if match is None:
                break
            variables[match.group(1)] = self._expand_variables(match.group(2), variables) if persistent else None
        self.logger.debug("The command assigned %d variables, persistent is %s.", len(assignments), persistent)

    def _enter(
        self,
        scope: Tuple[int, ...],
        folders: Dict[Tuple[int, ...], Path],
        variables: Dict[Tuple[int, ...], Dict[str, Optional[str]]],
    ) -> None:
        """Open a subshell the first time one of its commands runs: it starts in its parent's folder and variables.

        Args:
            scope (Tuple[int, ...]): The subshells the command runs in, outermost first.
            folders (Dict[Tuple[int, ...], Path]): The folder of each subshell opened so far, updated in place.
            variables (Dict[Tuple[int, ...], Dict[str, Optional[str]]]): The variables of each subshell opened so far,
                updated in place.

        Notes:
            A subshell is a copy of its parent when it opens: what it changes never reaches its parent.
        """
        if scope in folders:
            return
        self._enter(scope[:-1], folders, variables)
        folders[scope] = folders[scope[:-1]]
        variables[scope] = dict(variables[scope[:-1]])
        self.logger.debug("A subshell opens in %s.", folders[scope])

    def _moved(self, current: Path, word: str, variables: Dict[str, Optional[str]]) -> Path:
        """Return the folder a ``cd`` or a ``git -C`` to a word leads to, or the current one when it leads nowhere.

        Args:
            current (Path): The folder the command is in.
            word (str): The folder the command names.
            variables (Dict[str, Optional[str]]): The variables the command assigned so far.

        Returns:
            Path: The resolved folder named, when it exists, else ``current``.
        """
        target = self._expand_variables(word, variables)
        candidate = current / Path(target).expanduser() if target is not None else current
        if not candidate.is_dir():
            self.logger.debug("The folder named does not exist: the command stays in %s.", current)
            return current
        return candidate.resolve()

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder_of(self, command: str, cwd: str) -> str:
        """Return the folder the first git write of a command runs in.

        Args:
            command (str): The Bash command line.
            cwd (str): The session's folder.

        Returns:
            str: The folder of its ``git -C``, else the folder of the last ``cd`` before it in its own shell or in a
            shell that holds it, else ``cwd``.
        """
        segments = self.reader.scoped_segments(command)
        if segments is None:
            self.logger.debug("The subshells of the command cannot be told apart: it is read as the session's shell.")
            segments = self.reader.segments(command)
        if segments is None:
            self.logger.debug("The command cannot be read: the git write runs in %s.", cwd)
            return cwd
        folders: Dict[Tuple[int, ...], Path] = {(): Path(cwd)}
        variables: Dict[Tuple[int, ...], Dict[str, Optional[str]]] = {(): {}}
        for words, in_session, scope, _ in segments:
            self._enter(scope, folders, variables)
            if in_session:
                self._assign(words, variables[scope])
            if len(words) == 2 and words[0] == "cd" and in_session:
                folders[scope] = self._moved(folders[scope], words[1], variables[scope])
            text = self.reader.code_of(shlex.join(words))
            if self.WRITES.search(text) or self.PR_MERGE.search(text):
                for index, word in enumerate(words[:-1]):
                    if word == "-C" and index > 0 and words[index - 1] == "git":
                        folder = str(self._moved(folders[scope], words[index + 1], variables[scope]))
                        self.logger.debug("The git write runs in %s, its -C.", folder)
                        return folder
                self.logger.debug("The git write runs in %s.", folders[scope])
                return str(folders[scope])
        return str(folders[()])
