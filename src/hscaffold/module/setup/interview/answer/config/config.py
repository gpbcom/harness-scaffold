from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Union

# Third-party imports
from pydantic import BaseModel, JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.module.config import ModulesConfig
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.project.config import ProjectConfig
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.carry.carry import AnswerCarry
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.module.setup.exception import SESetupInterviewAnswerInvalidError
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder


class InterviewAnswers:
    """The answers of the requirements interview in harness.yaml: carried there, then read back by the wizard.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the file read and written in the folder.
        LIST_SECTIONS (ClassVar[Tuple[str, ...]]): The sections that hold a list of the answers' values.
        logger (Logger): The logger of the answers.

    Notes:
        - **No value is ever logged**, only key names, type names and counts.
        - ``read`` gives the keys of the file as prefilled wizard answers, and writes nothing.
        - ``carry`` is whole or not at all: every key is computed first, then the file is written once.
        - A key the file already holds with another value is never overwritten unless it is named.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    LIST_SECTIONS: ClassVar[Tuple[str, ...]] = ("languages",)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the answers.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_carried(self, answer: InterviewAnswer) -> bool:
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

    def _carried_value(self, answer: InterviewAnswer) -> Optional[str]:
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

    def _saved_data(self, folder: Path) -> JsonValue:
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

    def _differing(self, values: Sequence[AnswerCarry], data: JsonValue) -> List[str]:
        """List the keys the file holds with another value.

        Args:
            values (Sequence[AnswerCarry]): The values to carry.
            data (JsonValue): The parsed file.

        Returns:
            List[str]: The differing keys, sorted.
        """
        found: List[str] = []
        for item in values:
            present, held = self._held(data, item.key)
            if present and held != item.value:
                found.append(item.key)
        self.logger.debug("%d keys differ.", len(found))
        return sorted(found)

    def _refuse(self, name: str) -> SESetupInterviewAnswerInvalidError:
        """Build the refusal that names a field.

        Args:
            name (str): The key, or the file name, that is refused.

        Returns:
            SESetupInterviewAnswerInvalidError: The exception to raise.
        """
        return SESetupInterviewAnswerInvalidError(
            f"The interview answer {name!r} is invalid.",
            f"Correct {name} in {self.CONFIG_FILE}, or delete it to be asked again.",
        )

    def _items(self, key: str, raw: JsonValue) -> List[JsonValue]:
        """Check that a list key holds a list.

        Args:
            key (str): The key, named if the value is no list.
            raw (JsonValue): The parsed value.

        Returns:
            List[JsonValue]: The entries.

        Raises:
            SESetupInterviewAnswerInvalidError: If the value is no list.
        """
        if not isinstance(raw, list):
            self.logger.error("The interview answer %s is refused: %s.", key, "none")
            raise self._refuse(key)
        return raw

    def _value(self, key: str, raw: JsonValue) -> Union[BaseModel, List[BaseModel]]:
        """Build the model, or the list of models, of one key.

        Args:
            key (str): A key of ``WizardAnswers.INTERVIEW_KEYS``.
            raw (JsonValue): Its parsed value.

        Returns:
            Union[BaseModel, List[BaseModel]]: The validated value, as the model or list the wizard answers hold.

        Raises:
            SESetupInterviewAnswerInvalidError: If the value is refused.
        """
        try:
            match key:
                case "project":
                    return ProjectConfig.model_validate(raw)
                case "languages":
                    return [LanguageChoice.model_validate(entry) for entry in self._items(key, raw)]
                case "git":
                    return GitConfig.model_validate(raw)
                case "project-management":
                    return ProjectManagementConfig.model_validate(raw)
                case "ai-tools":
                    return [AiToolConfig.model_validate(entry) for entry in self._items(key, raw)]
                case _:
                    return ModulesConfig.model_validate(raw)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The interview answer %s is refused: %s.", key, type(error).__name__)
            raise self._refuse(key) from error

    def _data(self, path: Path) -> Dict[str, JsonValue]:
        """Read the file as a mapping.

        Args:
            path (Path): The harness.yaml file.

        Returns:
            Dict[str, JsonValue]: Its top-level keys.

        Raises:
            SESetupInterviewAnswerInvalidError: If the file cannot be read or is no mapping.
        """
        self.logger.debug("Reading the interview answers of %s.", path)
        try:
            data = HarnessConfigFile().read_data(path)
        except SEHarnessFileError as error:
            self.logger.error("The interview answer %s is refused: %s.", self.CONFIG_FILE, type(error).__name__)
            raise self._refuse(self.CONFIG_FILE) from error
        if data is None:
            return {}
        if not isinstance(data, dict):
            self.logger.error("The interview answer %s is refused: %s.", self.CONFIG_FILE, "none")
            raise self._refuse(self.CONFIG_FILE)
        return data

    ############################
    # Publicly Exposed Methods #
    ############################

    def values(self, record: InterviewRecord) -> List[AnswerCarry]:
        """Give the harness keys the record's answered answers carry.

        Args:
            record (InterviewRecord): The interview record.

        Returns:
            List[AnswerCarry]: One entry per key in the order first seen, the list of values for a list section.
        """
        found: Dict[str, Union[str, List[str]]] = {}
        lists: Dict[str, List[str]] = {}
        for topic in record.topics:
            for answer in topic.answers:
                value = self._carried_value(answer)
                if not self._is_carried(answer) or value is None or answer.harness_key is None:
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
        return [AnswerCarry(key=key, value=value) for key, value in found.items()]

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
        found = self._differing(self.values(record), self._saved_data(folder))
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
        data = self._saved_data(folder)
        differing = self._differing(values, data)
        todo: Dict[str, JsonValue] = {}
        for item in values:
            present, _ = self._held(data, item.key)
            if not present or (item.key in differing and item.key in overwrite):
                todo[item.key] = item.model_dump(mode="json")["value"]
        left = [key for key in differing if key not in todo]
        if todo:
            HarnessConfigFile().write_keys(todo, folder / self.CONFIG_FILE)
        self.logger.info("Wrote %d keys, left %d differing.", len(todo), len(left))
        return sorted(todo), left

    def read(self, folder: Path) -> WizardAnswers:
        """Read the answers the interview already gave.

        Args:
            folder (Path): The project folder.

        Returns:
            WizardAnswers: The answers, empty when the folder holds no harness.yaml.

        Raises:
            SESetupInterviewAnswerInvalidError: If the file or one of its keys is refused.
        """
        path = folder / self.CONFIG_FILE
        if not path.exists():
            self.logger.debug("No %s in the folder.", self.CONFIG_FILE)
            return WizardAnswers()
        data = self._data(path)
        taken = [key for key in WizardAnswers.INTERVIEW_KEYS if key in data]
        for key in data:
            if key not in taken:
                self.logger.debug("Left the key %s alone.", key)
        update: Dict[str, Union[BaseModel, List[BaseModel]]] = {
            key.replace("-", "_"): self._value(key, data[key]) for key in taken
        }
        self.logger.info("Took %d answers from the interview.", len(taken))
        return WizardAnswers().model_copy(update={**update, "from_interview": taken})
