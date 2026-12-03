from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Optional, Tuple


class ProtectedBranchJudge:
    """The judgement of whether a command rewrites a protected branch: ``develop``, ``master`` or ``main`` (TKT-25).

    Attributes:
        PROTECTED (Tuple[str, ...]): The branches never rebased, reset, force-pushed or deleted.
        REBASE (re.Pattern[str]): A ``git rebase``, with its arguments.
        RESET (re.Pattern[str]): A ``git reset``.
        PUSH (re.Pattern[str]): A ``git push``, with its arguments.
        FORCE (re.Pattern[str]): An option of a push that forces it or deletes the branch.
        logger (Logger): Logger instance.
    """

    PROTECTED: ClassVar[Tuple[str, ...]] = ("develop", "master", "main")
    REBASE: ClassVar[re.Pattern[str]] = re.compile(r"\bgit\s+(?:-C\s+\S+\s+|-c\s+\S+\s+)*rebase\b([^|;&\n]*)")
    RESET: ClassVar[re.Pattern[str]] = re.compile(r"\bgit\s+(?:-C\s+\S+\s+|-c\s+\S+\s+)*reset\b")
    PUSH: ClassVar[re.Pattern[str]] = re.compile(r"\bgit\s+(?:-C\s+\S+\s+)*push\b([^|;&\n]*)")
    FORCE: ClassVar[re.Pattern[str]] = re.compile(
        r"(?:^|\s)(?:--force(?:-with-lease)?(?:=\S*)?|-f|--delete|-d)(?=\s|$)"
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the judge.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def rewritten(self, command: str, branch: str) -> str:
        """Return the protected branch a command would rebase, reset, force-push or delete.

        Args:
            command (str): The command, without its heredoc bodies and quoted strings.
            branch (str): The branch of the folder the command runs in.

        Returns:
            str: The protected branch, or an empty string when the command rewrites none.
        """
        for rebase in self.REBASE.finditer(command):
            words = rebase.group(1).split()
            positional = [
                word
                for index, word in enumerate(words)
                if not word.startswith("-") and (index == 0 or words[index - 1] != "--onto")
            ]
            if len(positional) >= 2 and positional[1] in self.PROTECTED:
                self.logger.debug("A rebase of the protected branch %s is found.", positional[1])
                return positional[1]
            if len(positional) < 2 and branch in self.PROTECTED:
                self.logger.debug("A rebase of the current protected branch %s is found.", branch)
                return branch
        if self.RESET.search(command) and branch == "master":
            self.logger.debug("A reset of the branch master is found.")
            return branch
        for push in self.PUSH.finditer(command):
            words = push.group(1).split()
            forced = self.FORCE.search(push.group(1)) is not None
            for word in words:
                name = word.lstrip("+").split(":")[-1]
                if name in self.PROTECTED and (forced or word.startswith(("+", ":"))):
                    self.logger.debug("A forced push or delete of the protected branch %s is found.", name)
                    return name
        self.logger.debug("The command rewrites no protected branch.")
        return ""
