from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.mode.report.screen.screen import InterviewReportScreen
from hscaffold.module.setup.interview.record.record import InterviewRecordFile


class InterviewReport:
    """The check of ``hscaffold interview --report``: read the record and print its coverage.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file whose keys are listed.
        LOADING (ClassVar[str]): The line printed before the record is read.
        roots (ScopeRoots): The folders of the project and of the user.
        console (TerminalConsole): The console the report is printed through.
        logger (Logger): The logger of the report.

    Notes:
        - **The check never writes a file**, and works without a terminal.
        - Only key names of ``harness.yaml`` are read out, never a value.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    LOADING: ClassVar[str] = "Reading {path}..."

    def __init__(
        self, roots: ScopeRoots, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the report.

        Args:
            roots (ScopeRoots): The folders of the project and of the user.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.roots = roots
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _holds(self, data: Dict[str, JsonValue], key: str) -> bool:
        """Tell whether a mapping holds a dotted key.

        Args:
            data (Dict[str, object]): The content of the configuration file.
            key (str): The dotted path of the key.

        Returns:
            bool: ``True`` when each part of the path is a key of the level below.
        """
        level: JsonValue = data
        for part in key.split("."):
            if not isinstance(level, dict) or part not in level:
                self.logger.debug("The key is not held.")
                return False
            level = level[part]
        self.logger.debug("The key is held.")
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def keys_written(self, record: InterviewRecord) -> List[str]:
        """List the keys of the answered answers that ``harness.yaml`` holds.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[str]: The dotted keys, sorted, each once, or an empty list when the file is missing or unreadable.
        """
        path = self.roots.project / self.CONFIG_FILE
        if not path.is_file():
            self.logger.debug("There is no %s.", self.CONFIG_FILE)
            return []
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.warning("The %s cannot be read: %s.", self.CONFIG_FILE, type(error).__name__)
            return []
        if not isinstance(data, dict):
            return []
        wanted: Set[str] = {
            answer.harness_key
            for item in record.topics
            for answer in item.answers
            if answer.state == AnswerState.ANSWERED and answer.harness_key
        }
        keys = sorted(key for key in wanted if self._holds(data, key))
        self.logger.info("Found %d keys written to %s.", len(keys), self.CONFIG_FILE)
        return keys

    def report(self) -> ExitCode:
        """Read the record and print its coverage.

        Returns:
            ExitCode: ``SUCCESS`` when the record is confirmed or can be confirmed, else ``FAILURE``.

        Raises:
            SEInterviewRecordMissing: If the record does not exist.
            SEInterviewRecordConflicted: If the record holds Git conflict markers.
            SEInterviewRecordUnparsable: If the record cannot be parsed.
        """
        path: Path = self.roots.project / InterviewRecordFile.RECORD_PATH
        self.console.write(self.LOADING.format(path=InterviewRecordFile.RECORD_PATH))
        record = InterviewRecordFile().read(path)
        InterviewReportScreen(self.console).display(record, InterviewRecordFile.RECORD_PATH, self.keys_written(record))
        ok = record.status == RecordStatus.CONFIRMED or record.is_confirmable
        self.logger.info("The report ends with %s.", "success" if ok else "failure")
        return ExitCode.SUCCESS if ok else ExitCode.FAILURE
