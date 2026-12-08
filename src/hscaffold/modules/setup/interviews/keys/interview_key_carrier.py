from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.models.interviews.answers.answer import InterviewAnswer
from hscaffold.models.interviews.answers.enums import AnswerState
from hscaffold.models.interviews.records.record import InterviewRecord
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.interviews.answers.interview_answer_recorder import AnswerRecorder


class InterviewKeyCarrier:
    """Carries the technical answers of an interview record into harness.yaml.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the file written in the folder.
        LIST_SECTIONS (ClassVar[Tuple[str, ...]]): The sections that hold a list of the answers' values.
        logger (Logger): The logger of the carrier.

    Notes:
        - **No value is ever logged**, only key names and counts.
        - A write is whole or not at all: every key is computed first, then the file is written once.
        - A key the file already holds with another value is never overwritten unless it is named.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    LIST_SECTIONS: ClassVar[Tuple[str, ...]] = ("languages",)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the carrier.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _carried(self, answer: InterviewAnswer) -> bool:
        """Tell whether an answer is carried to harness.yaml.

        Args:
            answer (InterviewAnswer): The answer to judge.

        Returns:
            bool: ``True`` for an answered answer whose key is one the wizard reads and that holds a value.
        """
        key = answer.harness_key
        if answer.state != AnswerState.ANSWERED or not key:
            return False
        top = key.split(".")[0]
        if top not in WizardAnswers.INTERVIEW_KEYS or ("." not in key and key not in self.LIST_SECTIONS):
            self.logger.debug("Left the key %s alone.", key)
            return False
        return True

    def _value_of(self, answer: InterviewAnswer) -> Optional[str]:
        """Give the value of an answer.

        Args:
            answer (InterviewAnswer): The answer.

        Returns:
            Optional[str]: Its option when it is not the free one, else its text.
        """
        if answer.option and answer.option != AnswerRecorder.FREE_OPTION:
            return answer.option
        self.logger.debug("The answer %s carries its text.", answer.id)
        return answer.answer

    def _held(self, data: JsonValue, key: str) -> Tuple[bool, JsonValue]:
        """Look a dotted key up in parsed harness.yaml data.

        Args:
            data (JsonValue): The parsed file.
            key (str): The dotted key.

        Returns:
            Tuple[bool, JsonValue]: Whether the file holds the key, and its value.
        """
        current = data
        for part in key.split("."):
            if not isinstance(current, dict) or part not in current:
                self.logger.debug("The file lacks the key %s.", key)
                return False, None
            current = current[part]
        return True, current

    def _data(self, folder: Path) -> JsonValue:
        """Read the data of the folder's harness.yaml, if it exists.

        Args:
            folder (Path): The project folder.

        Returns:
            JsonValue: The parsed data, ``None`` when there is no file.
        """
        path = folder / self.CONFIG_FILE
        if not path.exists():
            self.logger.debug("No %s in the folder.", self.CONFIG_FILE)
            return None
        return HarnessConfigFile().read_data(path)

    def _differing(self, values: Dict[str, JsonValue], data: JsonValue) -> List[str]:
        """List the keys the file holds with another value.

        Args:
            values (Dict[str, JsonValue]): The values to carry.
            data (JsonValue): The parsed file.

        Returns:
            List[str]: The differing keys, sorted.
        """
        found: List[str] = []
        for key, value in values.items():
            present, held = self._held(data, key)
            if present and held != value:
                found.append(key)
        self.logger.debug("%d keys differ.", len(found))
        return sorted(found)

    ############################
    # Publicly Exposed Methods #
    ############################

    def values(self, record: InterviewRecord) -> Dict[str, JsonValue]:
        """Give the harness keys the record's answered answers carry.

        Args:
            record (InterviewRecord): The interview record.

        Returns:
            Dict[str, JsonValue]: One entry per key, the list of values for a list section.
        """
        found: Dict[str, JsonValue] = {}
        lists: Dict[str, List[str]] = {}
        for topic in record.topics:
            for answer in topic.answers:
                value = self._value_of(answer)
                if not self._carried(answer) or value is None or answer.harness_key is None:
                    continue
                key = answer.harness_key
                if key in self.LIST_SECTIONS:
                    entries = lists.setdefault(key, [])
                    if value not in entries:
                        entries.append(value)
                    found[key] = list(entries)
                else:
                    found[key] = value
        self.logger.debug("The record carries %d keys.", len(found))
        return found

    def differences(self, record: InterviewRecord, folder: Path) -> List[str]:
        """List the carried keys the folder's harness.yaml holds with another value.

        Args:
            record (InterviewRecord): The interview record.
            folder (Path): The project folder.

        Returns:
            List[str]: The differing keys, sorted.

        Raises:
            SEHarnessFileUnreadable: If the file cannot be read.
            SEHarnessFileUnparsable: If the file is not valid YAML.
        """
        found = self._differing(self.values(record), self._data(folder))
        self.logger.info("Found %d differing keys.", len(found))
        return found

    def carry(
        self, record: InterviewRecord, folder: Path, overwrite: Sequence[str] = ()
    ) -> Tuple[List[str], List[str]]:
        """Write the carried keys the file lacks, and the named ones that differ.

        Args:
            record (InterviewRecord): The interview record.
            folder (Path): The project folder.
            overwrite (Sequence[str]): The differing keys that may be overwritten.

        Returns:
            Tuple[List[str], List[str]]: The keys written, sorted, and the differing keys left alone, sorted.

        Raises:
            SEHarnessFileKeyInvalid: If a value is refused, and then nothing is written.
            SEHarnessConfigCredential: If a key names a credential, and then nothing is written.
        """
        values = self.values(record)
        data = self._data(folder)
        differing = self._differing(values, data)
        todo: Dict[str, JsonValue] = {}
        for key, value in values.items():
            present, _ = self._held(data, key)
            if not present or (key in differing and key in overwrite):
                todo[key] = value
        left = [key for key in differing if key not in todo]
        if todo:
            HarnessConfigFile().write_keys(todo, folder / self.CONFIG_FILE)
        self.logger.info("Wrote %d keys, left %d differing.", len(todo), len(left))
        return sorted(todo), left
