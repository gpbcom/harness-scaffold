from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.hooks.models.format_outcome import FormatOutcome
from bootstrap_harness.models.json_types import JsonTypes


class EditedFileFormatter:
    """The formatting of the one file an edit tool changed, with the formatter of its language (TKT-13).

    Attributes:
        TOOLS (Tuple[str, ...]): The tools whose file is formatted.
        TIMEOUT_S (int): How long a formatter may run.
        TAIL_LINES (int): How many lines of a failed formatter's output are reported.
        NOT_FOUND_CODE (int): The exit code of a shell whose command is not installed.
        FAILED_CODE (int): The exit code of the hook when the formatter failed, which Claude Code shows the agent.
        CATALOGUE (str): The catalogue of the formatters, relative to the work tree.
        fallback_catalogue (Path): The catalogue read when the work tree has none: the one beside the hook.
        logger (Logger): Logger instance.

    Notes:
        - The formatters are listed in ``.claude/hooks/formatters.json``: the first whose ``match`` finds the
          file's path, relative to its work tree, formats it.
        - **A missing tool, a file outside a work tree or a formatter not ready skips the file**: only a formatter
          that fails, or runs too long, sends the edit back to the agent.
    """

    TOOLS: ClassVar[Tuple[str, ...]] = ("Edit", "Write", "MultiEdit")
    TIMEOUT_S: ClassVar[int] = 120
    TAIL_LINES: ClassVar[int] = 20
    NOT_FOUND_CODE: ClassVar[int] = 127
    FAILED_CODE: ClassVar[int] = 2
    CATALOGUE: ClassVar[str] = ".claude/hooks/formatters.json"

    def __init__(self, fallback_catalogue: Path, logger: Optional[Logger] = None) -> None:
        """Create the formatter.

        Args:
            fallback_catalogue (Path): The catalogue read when the work tree has none.
            logger (Optional[Logger]): Logger instance.
        """
        self.fallback_catalogue = fallback_catalogue
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _top_of(self, folder: Path) -> Optional[Path]:
        """Return the git top level of a folder.

        Args:
            folder (Path): The folder.

        Returns:
            Optional[Path]: The resolved top, or ``None`` outside a work tree.
        """
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"], cwd=folder, capture_output=True, text=True, check=False
            )
        except (FileNotFoundError, NotADirectoryError):
            self.logger.debug("The folder %s cannot be read by git.", folder)
            return None
        out = result.stdout.strip()
        if result.returncode != 0 or not out:
            self.logger.debug("The folder %s is outside a work tree.", folder)
            return None
        return Path(out).resolve()

    def _load_formatters(self, top: Path) -> List[JsonTypes.Object]:
        """Load the catalogue of the work tree, else the one beside the hook.

        Args:
            top (Path): The top of the work tree.

        Returns:
            List[JsonTypes.Object]: The formatters, empty when the catalogue cannot be read.
        """
        candidate = top / self.CATALOGUE
        path = candidate if candidate.is_file() else self.fallback_catalogue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.info("The catalogue %s cannot be read (%s).", path, type(error).__name__)
            return []
        formatters = data.get("formatters") if isinstance(data, dict) else None
        return formatters if isinstance(formatters, list) else []

    def _command_for(self, formatter: JsonTypes.Object, relative: str) -> List[str]:
        """Return the formatter's command with ``{file}`` replaced by the relative path.

        Args:
            formatter (JsonTypes.Object): The formatter.
            relative (str): The file, relative to its work tree.

        Returns:
            List[str]: The command, empty when the formatter has none.
        """
        parts = formatter.get("run")
        if not isinstance(parts, list):
            self.logger.debug("The formatter %s has no command.", formatter.get("name"))
            return []
        return [str(part).replace("{file}", relative) for part in parts]

    def _ready(self, formatter: JsonTypes.Object, top: Path) -> bool:
        """Tell whether every path the formatter ``needs`` exists in the work tree.

        Args:
            formatter (JsonTypes.Object): The formatter.
            top (Path): The top of the work tree.

        Returns:
            bool: ``True`` when the formatter can run.

        Notes:
            A formatter of a workspace that is not set up yet (prettier before the pnpm workspace and its
            ``node_modules`` exist) is skipped silently, like a formatter whose tool is not installed.
        """
        needs = formatter.get("needs")
        names = [needs] if isinstance(needs, str) else needs if isinstance(needs, list) else []
        ready = all((top / str(name)).exists() for name in names)
        self.logger.debug("The formatter needs %d paths: ready is %s.", len(names), ready)
        return ready

    def _run_formatter(self, formatter: JsonTypes.Object, top: Path, relative: str) -> FormatOutcome:
        """Run one formatter on one file.

        Args:
            formatter (JsonTypes.Object): The formatter.
            top (Path): The top of the work tree, where it runs.
            relative (str): The file, relative to the work tree.

        Returns:
            FormatOutcome: The exit code of the hook and what it reports.
        """
        name = str(formatter.get("name", "formatter"))
        command = self._command_for(formatter, relative)
        if not command or not self._ready(formatter, top):
            self.logger.debug("%s is not ready, %s is left as it is.", name, relative)
            return FormatOutcome(0, None)
        try:
            result = subprocess.run(
                command, cwd=top, capture_output=True, text=True, timeout=self.TIMEOUT_S, check=False
            )
        except FileNotFoundError:
            self.logger.info("%s is not installed.", command[0])
            return FormatOutcome(0, f"{name} skipped: {command[0]} is not installed.")
        except subprocess.TimeoutExpired:
            self.logger.info("%s timed out on %s.", name, relative)
            return FormatOutcome(self.FAILED_CODE, f"{name} failed on {relative}\ntimed out after {self.TIMEOUT_S} s")
        if result.returncode == 0:
            self.logger.info("Formatted %s with %s.", relative, name)
            return FormatOutcome(0, None)
        if result.returncode == self.NOT_FOUND_CODE:
            self.logger.info("%s is not installed.", command[0])
            return FormatOutcome(0, f"{name} skipped: {command[0]} is not installed.")
        tail = (result.stdout + result.stderr).strip().splitlines()[-self.TAIL_LINES :]
        self.logger.info("%s failed on %s with exit code %d.", name, relative, result.returncode)
        return FormatOutcome(self.FAILED_CODE, f"{name} failed on {relative}\n" + "\n".join(tail))

    def _edited_file(self, payload: JsonTypes.Value) -> Optional[Path]:
        """Return the file an edit tool call changed.

        Args:
            payload (JsonTypes.Value): The PostToolUse payload, as read from stdin.

        Returns:
            Optional[Path]: The resolved file, or ``None`` when the call is no edit or the file does not exist.
        """
        if not isinstance(payload, dict) or payload.get("tool_name") not in self.TOOLS:
            self.logger.debug("The payload is no edit tool call.")
            return None
        tool_input = payload.get("tool_input")
        raw = tool_input.get("file_path") if isinstance(tool_input, dict) else None
        if not raw or not isinstance(raw, str):
            self.logger.debug("The edit tool call names no file.")
            return None
        path = Path(raw)
        if not path.is_absolute():
            path = Path(str(payload.get("cwd") or ".")) / path
        path = path.resolve()
        if not path.is_file():
            self.logger.debug("The edited file %s does not exist.", path)
            return None
        return path

    ############################
    # Publicly Exposed Methods #
    ############################

    def format_edited(self, payload: JsonTypes.Value) -> FormatOutcome:
        """Format the file of one PostToolUse payload.

        Args:
            payload (JsonTypes.Value): The payload, as read from stdin: ``tool_name``, ``tool_input.file_path`` and
            ``cwd``.

        Returns:
            FormatOutcome: The exit code of the hook and what it reports.
        """
        path = self._edited_file(payload)
        if path is None:
            self.logger.debug("No edited file to format.")
            return FormatOutcome(0, None)
        top = self._top_of(path.parent)
        if top is None:
            self.logger.debug("The edited file is outside a work tree: it is left as it is.")
            return FormatOutcome(0, None)
        try:
            relative = path.relative_to(top).as_posix()
        except ValueError:
            self.logger.debug("The edited file is outside %s: it is left as it is.", top)
            return FormatOutcome(0, None)
        for formatter in self._load_formatters(top):
            if re.search(str(formatter.get("match", "")), relative):
                return self._run_formatter(formatter, top, relative)
        self.logger.debug("No formatter for %s.", relative)
        return FormatOutcome(0, None)
