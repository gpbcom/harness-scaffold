from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, JsonValue, ValidationError

# First-party imports
from hscaffold.config.exceptions import SEHarnessFileError
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.exceptions.base_exceptions import SEInvalidModelException
from hscaffold.models.config.ai_tools.ai_tool_config import AiToolConfig
from hscaffold.models.config.git.git_config import GitConfig
from hscaffold.models.config.modules.modules_config import ModulesConfig
from hscaffold.models.config.project.project_config import ProjectConfig
from hscaffold.models.config.project_management.project_management_config import ProjectManagementConfig
from hscaffold.models.setup.language_choices.language_choice import LanguageChoice
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.exceptions import SESetupInterviewAnswerInvalidError


class InterviewAnswers:
    """Turns the keys the requirements interview wrote to harness.yaml into prefilled wizard answers.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the file read in the folder.
        logger (Logger): The logger of the reader.

    Notes:
        - **No value of the file is ever logged**, only key names and type names.
        - Nothing is written.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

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
