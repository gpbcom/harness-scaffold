from __future__ import annotations

# Standard library imports
import asyncio
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, TextIO

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.hook.enums import HookVerdict
from hscaffold.module.rule.hook.git.commit.commit import GitCommitHook
from hscaffold.module.rule.hook.git.git import GitHook
from hscaffold.module.rule.hook.git.push.push import GitPushHook
from hscaffold.module.rule.hook.git.setup.setup import GitHookSetup


class GitHookFlow:
    """Answer the Git hooks and install them.

    Attributes:
        root (Path): The top folder of the work tree.
        source (TextIO): The stream ``pre-push`` reads its references from.
        out (TextIO): The stream the written paths are printed to.
        err (TextIO): The stream the messages are written to.
        logger (Logger): The logger of the flow.
    """

    def __init__(
        self,
        root: Optional[Path] = None,
        source: Optional[TextIO] = None,
        out: Optional[TextIO] = None,
        err: Optional[TextIO] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Optional[Path]): The top folder of the work tree, the current one when ``None``.
            source (Optional[TextIO]): The input stream, standard input when ``None``.
            out (Optional[TextIO]): The output stream, standard output when ``None``.
            err (Optional[TextIO]): The error stream, standard error when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root if root else Path.cwd()
        self.source = source if source else sys.stdin
        self.out = out if out else sys.stdout
        self.err = err if err else sys.stderr
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _hook(self, name: str) -> Optional[GitHook]:
        """Build the hook of a name.

        Args:
            name (str): The name Git gives the hook.

        Returns:
            Optional[GitHook]: The hook, or ``None`` when the name is unknown.
        """
        pre_commit, pre_push = GitHookSetup.HOOKS
        if name == pre_commit:
            self.logger.debug("Building the pre-commit hook.")
            return GitCommitHook(self.root)
        if name == pre_push:
            self.logger.debug("Building the pre-push hook.")
            return GitPushHook(self.root, self.source.read().splitlines())
        self.logger.warning("An unknown Git hook was asked for.")
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def answer(self, name: str) -> ExitCode:
        """Run one Git hook and write its messages.

        Args:
            name (str): The name of the hook, ``pre-commit`` or ``pre-push``.

        Returns:
            ExitCode: ``SUCCESS`` when the operation may go on, ``USAGE`` when it is refused or the name is unknown.
        """
        hook = self._hook(name)
        if hook is None:
            self.err.write(f"Unknown Git hook, the hooks are {', '.join(GitHookSetup.HOOKS)}.\n")
            return ExitCode.USAGE
        decision = asyncio.run(hook.judge())
        self.err.write("".join(f"{message}\n" for message in decision.messages))
        self.logger.info("The Git hook ended with the verdict %s.", decision.verdict.value)
        return ExitCode.USAGE if decision.verdict == HookVerdict.REFUSE else ExitCode.SUCCESS

    def setup(self) -> ExitCode:
        """Install the Git hooks and print the written paths.

        Returns:
            ExitCode: ``SUCCESS``.
        """
        written = asyncio.run(GitHookSetup(self.root).install())
        self.out.write("".join(f"{path}\n" for path in written))
        self.logger.info("Set up %d Git hooks.", len(written))
        return ExitCode.SUCCESS
