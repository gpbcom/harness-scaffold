from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.hooks.role_guard.gh_command_judge import GhCommandJudge
from bootstrap_harness.hooks.role_guard.role_command_words import RoleCommandWords
from bootstrap_harness.hooks.shell.bash_command_reader import BashCommandReader


class RefusedCommandJudge:
    """The judgement of one simple command against BR-F25-05, for every role: no merge, no deployment.

    Attributes:
        SHELLS (Tuple[str, ...]): The shells whose ``-c`` command is read too.
        DEPLOY_VERBS (Dict[str, Set[str]]): For each deployment tool, the verbs that change a deployment.
        DEPTH_LIMIT (int): How deep an ``eval`` or a ``sh -c`` is read, at most.
        reader (BashCommandReader): Reads the command line of an ``eval`` or a ``sh -c``.
        words (RoleCommandWords): Reads the words of the command.
        gh (GhCommandJudge): Judges a ``gh`` command.
        logger (Logger): Logger instance.
    """

    SHELLS: ClassVar[Tuple[str, ...]] = ("sh", "bash", "zsh", "dash")
    DEPLOY_VERBS: ClassVar[Dict[str, Set[str]]] = {
        "kubectl": {"apply", "create", "delete", "patch", "replace", "edit", "scale", "rollout", "set"},
        "helm": {"install", "upgrade", "uninstall", "rollback"},
        "terraform": {"apply", "destroy"},
    }
    DEPTH_LIMIT: ClassVar[int] = 3

    def __init__(
        self,
        reader: Optional[BashCommandReader] = None,
        words: Optional[RoleCommandWords] = None,
        gh: Optional[GhCommandJudge] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the judge.

        Args:
            reader (Optional[BashCommandReader]): Reads a nested command line. Defaults to a new one.
            words (Optional[RoleCommandWords]): Reads the words of the command. Defaults to a new one.
            gh (Optional[GhCommandJudge]): Judges a ``gh`` command. Defaults to one on ``words``.
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = reader if reader else BashCommandReader()
        self.words = words if words else RoleCommandWords()
        self.gh = gh if gh else GhCommandJudge(self.words)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refused_inside(self, command: str, depth: int) -> str:
        """Return what a nested command line (of an ``eval`` or a ``sh -c``) does that BR-F25-05 refuses.

        Args:
            command (str): The nested command line.
            depth (int): How deep it is nested.

        Returns:
            str: What its first refused command does, or an empty string.
        """
        for segment in self.reader.segments(command) or []:
            found = self.refused_command(segment.words, depth + 1)
            if found:
                self.logger.debug("A nested command at depth %d is refused.", depth + 1)
                return found
        return ""

    ############################
    # Publicly Exposed Methods #
    ############################

    def refused_command(self, words: List[str], depth: int = 0) -> str:
        """Return what a simple command does that BR-F25-05 refuses.

        Args:
            words (List[str]): The words of the command.
            depth (int): How deep it is nested in an ``eval`` or a ``sh -c``.

        Returns:
            str: What it does, as the refusal says it, or an empty string when it is allowed.
        """
        words = self.words.command_words(words)
        if not words:
            self.logger.debug("The command has no words to judge.")
            return ""
        program = words[0]
        if program == "gh":
            return self.gh.refused_gh(words)
        if program == "git" and self.words.positionals(words)[:1] == ["merge"]:
            return "merge a branch"
        if program in self.DEPLOY_VERBS and any(word in self.DEPLOY_VERBS[program] for word in words[1:]):
            return f"change a deployment with {program}"
        if program == "eval" and depth < self.DEPTH_LIMIT:
            found = self._refused_inside(" ".join(words[1:]), depth)
            if found:
                return found
        if program in self.SHELLS and "-c" in words[1:-1] and depth < self.DEPTH_LIMIT:
            found = self._refused_inside(words[words.index("-c") + 1], depth)
            if found:
                return found
        self.logger.debug("The command %s refuses nothing.", program)
        return ""
