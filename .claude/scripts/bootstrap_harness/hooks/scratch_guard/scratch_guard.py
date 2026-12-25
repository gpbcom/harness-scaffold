from __future__ import annotations

# Standard library imports
import os
import re
import subprocess
import tempfile
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.models.pre_tool_use_decision import PreToolUseDecision
from bootstrap_harness.hooks.models.shell_segment import ShellSegment
from bootstrap_harness.hooks.pre_tool_use_guard import PreToolUseGuard
from bootstrap_harness.hooks.shell.bash_command_reader import BashCommandReader
from bootstrap_harness.models.json_types import JsonTypes


class ScratchGuard(PreToolUseGuard):
    """The PreToolUse guard of a worker's writes: only in its own worktree, never in a session's folder (TKT-5).

    Attributes:
        WORKER_AGENTS (Tuple[str, ...]): The agent types that work in a git worktree of their own.
        WRITE_TOOLS (Dict[str, str]): The tools that write a file, each with the key of the path it writes.
        SESSION_FOLDER (re.Pattern[str]): The folder of Claude Code's sessions right below a temporary root.
        WRITING_COMMANDS (Tuple[str, ...]): The commands that write or remove every path they are given.
        COPYING_COMMANDS (Tuple[str, ...]): The commands that write only the last path they are given.
        SHELLS (Tuple[str, ...]): The shells whose ``-c`` argument is a command line of its own.
        OWN_SCRATCH (str): The folder of a worker's worktree that holds its throwaway files, which git ignores.
        roots (Tuple[Path, ...]): The temporary roots that hold Claude Code's ``claude-<uid>`` folder.
        reader (BashCommandReader): Reads the simple commands of a command line.
        logger (Logger): Logger instance.

    Notes:
        - **A test-writer, implementer, frontend-implementer or doc-writer, their fixers included, never writes in a
          Claude Code session's folder** (``/tmp/claude-<uid>/...``, where the coordinator's scratchpad and its task
          outputs live) outside its own worktree: on 2026-12-24 a test-writer of T5.19 wrote
          ``scratchpad/probe/test_probe.py`` into the coordinator's scratchpad and wiped the coordinator's files
          there (L-192).
        - The agent type is the payload's ``agent_type``, read after its last ``:``. **The main session, which has
          none, keeps its scratchpad**, and so does every other agent type: they are left to the other guards.
        - A write is a ``Write``, ``Edit``, ``MultiEdit`` or ``NotebookEdit`` of the path, or a Bash command that
          redirects into it (``>``, ``>>``, ``&>``) or gives it to a command that writes or removes it (``rm``,
          ``mkdir``, ``touch``, ``tee``..., the destination of ``cp``). A relative path is read from the last ``cd``
          before it; a path holding a variable is not read. The ``-c`` argument of a shell is read as a command line
          of its own.
        - The worker's own worktree is the git top of its working folder; a path inside it is always allowed.
    """

    WORKER_AGENTS: ClassVar[Tuple[str, ...]] = ("doc-writer", "frontend-implementer", "implementer", "test-writer")
    WRITE_TOOLS: ClassVar[Dict[str, str]] = {
        "Edit": "file_path",
        "MultiEdit": "file_path",
        "NotebookEdit": "notebook_path",
        "Write": "file_path",
    }
    SESSION_FOLDER: ClassVar[re.Pattern[str]] = re.compile(r"^claude-\d+$")
    WRITING_COMMANDS: ClassVar[Tuple[str, ...]] = ("mkdir", "mv", "rm", "rmdir", "tee", "touch", "truncate")
    COPYING_COMMANDS: ClassVar[Tuple[str, ...]] = ("cp", "install", "ln", "rsync")
    SHELLS: ClassVar[Tuple[str, ...]] = ("bash", "sh", "zsh")
    OWN_SCRATCH: ClassVar[str] = ".scratch"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.roots = tuple(dict.fromkeys(Path(root).resolve() for root in ("/tmp", tempfile.gettempdir())))
        self.reader = BashCommandReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, source: JsonTypes.Object, key: str) -> str:
        """Return a string value of an object, or an empty string.

        Args:
            source (JsonTypes.Object): The object.
            key (str): The key.

        Returns:
            str: The value when it is a string, else an empty string.
        """
        value = source.get(key)
        return value if isinstance(value, str) else ""

    def _is_worker(self, payload: JsonTypes.Object) -> bool:
        """Tell whether the payload comes from an agent that works in a worktree of its own.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload.

        Returns:
            bool: True when the part of ``agent_type`` after its last ``:`` is one of ``WORKER_AGENTS``.
        """
        return self._text(payload, "agent_type").rsplit(":", 1)[-1] in self.WORKER_AGENTS

    def _in_session_folder(self, path: Path) -> bool:
        """Tell whether a path lies in Claude Code's sessions folder, ``claude-<uid>`` below a temporary root.

        Args:
            path (Path): The absolute path.

        Returns:
            bool: True when it does.
        """
        resolved = path.resolve()
        for root in self.roots:
            try:
                parts = resolved.relative_to(root).parts
            except ValueError:
                continue
            if parts and self.SESSION_FOLDER.match(parts[0]):
                self.logger.debug("The path %s is in a session's folder.", path)
                return True
        return False

    def _top_of(self, folder: Path) -> Optional[Path]:
        """Return the git top of a folder: the worker's own worktree.

        Args:
            folder (Path): The working folder of the call.

        Returns:
            Optional[Path]: The resolved top, or ``None`` when the folder is in no repository.
        """
        try:
            result = subprocess.run(
                ["git", "-C", str(folder), "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False
            )
        except OSError as error:
            self.logger.warning("The worktree of %s cannot be read (%s).", folder, type(error).__name__)
            return None
        top = result.stdout.strip()
        self.logger.debug("The working folder %s is in %s.", folder, top or "no repository")
        return Path(top).resolve() if result.returncode == 0 and top else None

    def _path_of(self, word: str, cwd: Path) -> Optional[Path]:
        """Return the absolute path a word of a command names.

        Args:
            word (str): The word.
            cwd (Path): The folder the command runs in.

        Returns:
            Optional[Path]: The path, or ``None`` when the word holds a variable or a substitution.
        """
        if not word or "$" in word or "`" in word:
            return None
        path = Path(os.path.expanduser(word))
        self.logger.debug("A command names the path %s.", word)
        return path if path.is_absolute() else cwd / path

    def _redirection(self, word: str) -> bool:
        """Tell whether a word is an output redirection whose next word is the file it writes.

        Args:
            word (str): The word.

        Returns:
            bool: True for ``>``, ``>>``, ``&>`` and ``>|``; False for an input or a ``>&`` that copies a descriptor.
        """
        return ">" in word and set(word) <= set("<>&|") and not word.endswith("&")

    def _segment_targets(self, words: List[str], cwd: Path) -> List[Path]:
        """Return the paths one simple command writes or removes.

        Args:
            words (List[str]): The words of the simple command.
            cwd (Path): The folder it runs in.

        Returns:
            List[Path]: Its redirection targets, every path of a writing command and the last path of a copying one.
        """
        written: List[str] = []
        arguments: List[str] = []
        index = 0
        while index < len(words):
            word = words[index]
            if self._redirection(word):
                written += words[index + 1 : index + 2]
                index += 2
                continue
            arguments.append(word)
            index += 1
        while arguments and "=" in arguments[0] and not arguments[0].startswith("-"):
            arguments = arguments[1:]
        name = PurePosixPath(arguments[0]).name if arguments else ""
        paths = [word for word in arguments[1:] if not word.startswith("-")]
        if name in self.WRITING_COMMANDS:
            written += paths
        elif name in self.COPYING_COMMANDS:
            written += paths[-1:]
        found = [path for path in (self._path_of(word, cwd) for word in written) if path is not None]
        self.logger.debug("A simple command writes %d paths.", len(found))
        return found

    def _bash_targets(self, segments: List[ShellSegment], cwd: Path) -> List[Path]:
        """Return the paths a command line writes or removes, each relative one read from the last ``cd`` before it.

        Args:
            segments (List[ShellSegment]): The simple commands of the command line.
            cwd (Path): The folder the command line starts in.

        Returns:
            List[Path]: The paths, in order.
        """
        found: List[Path] = []
        folder = cwd
        for segment in segments:
            words = segment.words
            if words and words[0] == "cd":
                moved = self._path_of(words[1] if len(words) > 1 else "~", folder)
                folder = moved if moved is not None else folder
                continue
            if words and PurePosixPath(words[0]).name in self.SHELLS and "-c" in words[:-1]:
                inner = self.reader.segments(words[words.index("-c") + 1])
                found += self._bash_targets(inner or [], folder)
            found += self._segment_targets(words, folder)
        self.logger.debug("A command line of %d simple commands writes %d paths.", len(segments), len(found))
        return found

    def _targets(self, payload: JsonTypes.Object, cwd: Path) -> List[Path]:
        """Return the paths a tool call writes.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload.
            cwd (Path): The working folder of the call.

        Returns:
            List[Path]: The written paths, none for a call that writes nothing or cannot be read.
        """
        tool = self._text(payload, "tool_name")
        raw_input = payload.get("tool_input")
        tool_input = raw_input if isinstance(raw_input, dict) else {}
        if tool in self.WRITE_TOOLS:
            path = self._path_of(self._text(tool_input, self.WRITE_TOOLS[tool]), cwd)
            return [path] if path is not None else []
        if tool == "Bash":
            return self._bash_targets(self.reader.segments(self._text(tool_input, "command")) or [], cwd)
        self.logger.debug("The tool %s writes no file the scratch guard reads.", tool or "?")
        return []

    ############################
    # Publicly Exposed Methods #
    ############################

    def decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
        """Judge one tool call of a worker against the rule that it writes only in its own worktree.

        Args:
            payload (JsonTypes.Object): The PreToolUse payload Claude Code sends on stdin.

        Returns:
            Optional[PreToolUseDecision]: A ``deny`` decision, or ``None`` to leave the call to the other guards.
        """
        if not isinstance(payload, dict) or not self._is_worker(payload):
            self.logger.debug("The scratch guard leaves a call of the main session or another agent alone.")
            return None
        cwd = Path(self._text(payload, "cwd") or ".").resolve()
        inside = [path for path in self._targets(payload, cwd) if self._in_session_folder(path)]
        if not inside:
            return None
        top = self._top_of(cwd)
        for path in inside:
            if top is not None and path.resolve().is_relative_to(top):
                continue
            self.logger.info("A worker wrote into a session's scratch folder: refused.")
            return PreToolUseDecision(
                "deny",
                f"{path} is in a Claude Code session's folder, outside your own worktree {top or cwd}. "  # noqa: E501
                "A worker writes only in its own worktree: that folder holds the coordinator's files. "
                f"Put a throwaway file in your worktree's {self.OWN_SCRATCH}/ folder, which git ignores (TKT-5).",
            )
        self.logger.debug("Every write into a session's folder is inside the worker's own worktree.")
        return None
