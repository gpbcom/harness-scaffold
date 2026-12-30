from __future__ import annotations

# Standard library imports
import shlex
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.hooks.models.pre_tool_use_rewrite import PreToolUseRewrite
from bootstrap_harness.models.json_types import JsonTypes


class TempRedirect:
    """The PreToolUse rewrite of a worker's Bash command: its temporary files beside the main checkout (TKT-27).

    Attributes:
        VARIABLES (Tuple[str, ...]): The variables every tool reads for its temporary folder, as Python's
            ``tempfile`` reads them.
        trees (CleanTrees): Gives the worker worktree its temporary folder.
        logger (Logger): Logger instance.

    Notes:
        - **Every Bash command run in a worker worktree** (``<main>/.claude/worktrees/<name>``, or a folder inside it)
          **starts with ``export TMPDIR=<folder> TMP=<folder> TEMP=<folder>``** on a line of its own, the folder being
          the worktree's own ``worker-<name>-tmp`` beside the main checkout (``CleanTrees.worker_temp``). pytest's base
          temporary folder, ``pytest-of-<user>``, and every other tool's scratch files then leave ``/tmp``: on
          2026-12-30 one live pytest a worker had started in its worktree held 407,750 files there, and ``/tmp``, a
          tmpfs of 1,048,576 inodes, ran out of them (L-205).
        - **Why a rewrite of the command**: it is the one mechanism of Claude Code that sets the environment of a
          command from where it runs. The PreToolUse hook receives each call's ``cwd`` and may return the call's input
          changed in ``hookSpecificOutput.updatedInput``. The ``env`` of the settings applies to the whole session,
          the main one included, and cannot name each worktree's folder; ``CLAUDE_ENV_FILE`` is written only by the
          SessionStart, Setup, CwdChanged and FileChanged hooks, for the whole session.
        - **It never stops a command**: a folder that cannot be made is a warning, and the command runs as it is.
        - The rewrite comes from the Bash hook already in place, ``guard_git.py``, rather than one more process before
          every command, and only when no guard refuses the call or asks the person: a refusal wins.
        - **It decides no permission**: the output holds no ``permissionDecision``, so the permission rules and auto
          mode judge the call as they would. The command line is kept whole after the first line, so that a comment,
          a heredoc or several lines run unchanged.
        - **Every command outside a worker worktree is left as it is**, the main session's in its own checkout
          included, and so is a command that already starts with its folder's line. The worktree is read from the
          call's folder alone, whoever runs it.
    """

    VARIABLES: ClassVar[Tuple[str, ...]] = ("TMPDIR", "TMP", "TEMP")

    def __init__(self, trees: Optional[CleanTrees] = None, logger: Optional[Logger] = None) -> None:
        """Create the rewrite.

        Args:
            trees (Optional[CleanTrees]): Gives the worker worktree its temporary folder. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.trees = trees if trees else CleanTrees()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line(self, folder: Path) -> str:
        """Return the first line of a rewritten command, which exports the temporary folder.

        Args:
            folder (Path): The worker's temporary folder.

        Returns:
            str: ``export TMPDIR=<folder> TMP=<folder> TEMP=<folder>``, the folder quoted for the shell.
        """
        quoted = shlex.quote(str(folder))
        return "export " + " ".join(f"{name}={quoted}" for name in self.VARIABLES)

    ############################
    # Publicly Exposed Methods #
    ############################

    def rewrite(self, payload: JsonTypes.Object) -> Optional[PreToolUseRewrite]:
        """Return the Bash call of a worker with its temporary folder exported first, or ``None`` to leave it.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload Claude Code sends on stdin.

        Returns:
            Optional[PreToolUseRewrite]: The new input of the call, or ``None`` for a call it leaves as it is.
        """
        raw_input = payload.get("tool_input")
        tool_input: JsonTypes.Object = raw_input if isinstance(raw_input, dict) else {}
        command = tool_input.get("command")
        cwd = payload.get("cwd")
        if payload.get("tool_name") != "Bash" or not isinstance(command, str) or not isinstance(cwd, str) or not cwd:
            self.logger.debug("The call is no Bash command with its folder: left as it is.")
            return None
        worktree = self.trees.workers.worktree_of(Path(cwd).absolute())
        if worktree is None:
            return None
        try:
            line = self._line(self.trees.worker_temp(worktree))
        except OSError as error:
            self.logger.warning("The temporary folder of %s cannot be made (%s).", worktree.name, type(error).__name__)
            return None
        if command.startswith(line + "\n"):
            self.logger.debug("The command already exports its temporary folder.")
            return None
        self.logger.info("A command of the worker worktree %s keeps its temporary files beside it.", worktree.name)
        return PreToolUseRewrite({**tool_input, "command": f"{line}\n{command}"})
