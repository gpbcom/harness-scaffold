from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Union

# First-party imports
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.config.modules.modules_config import ModulesConfig
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.configurations.exceptions import SESetupConfigurationIncompleteError


class WizardConfiguration:
    """The configuration the wizard's answers make, which the summary shows and harness.yaml saves.

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - It reads and writes no file and asks nothing.
        - No value of an answer is logged.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _missing_keys(self, answers: WizardAnswers) -> List[str]:
        """List the required sections the answers lack.

        Args:
            answers (WizardAnswers): The answers of the wizard.

        Returns:
            List[str]: The missing keys, in ``WizardAnswers.INTERVIEW_KEYS`` spelling and order.
        """
        held: Dict[str, bool] = {
            "project": answers.project is not None,
            "git": answers.git is not None,
            "project-management": answers.project_management is not None,
        }
        missing = [key for key in WizardAnswers.INTERVIEW_KEYS if key in held and not held[key]]
        self.logger.debug("Checked the required sections, %d missing.", len(missing))
        return missing

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(self, answers: WizardAnswers) -> HarnessConfig:
        """Turn the answers into the configuration.

        Args:
            answers (WizardAnswers): The answers of the wizard.

        Returns:
            HarnessConfig: The configuration, the default modules when none were answered.

        Raises:
            SESetupConfigurationIncompleteError: If the project, git or project-management section is missing.
        """
        missing = self._missing_keys(answers)
        if missing:
            self.logger.error("The answers lack %d required sections.", len(missing))
            raise SESetupConfigurationIncompleteError(
                f"The answers lack: {', '.join(missing)}.",
                "Answer every step of the wizard, then confirm the summary.",
            )
        languages: List[Union[str, Dict[str, str]]] = [choice.entry() for choice in answers.languages]
        self.logger.debug(
            "Building a configuration of %d languages and %d AI tools.", len(languages), len(answers.ai_tools)
        )
        return HarnessConfig.model_validate(
            {
                "project": answers.project,
                "languages": languages,
                "git": answers.git,
                "project-management": answers.project_management,
                "ai-tools": list(answers.ai_tools),
                "modules": answers.modules if answers.modules is not None else ModulesConfig(),
            }
        )
