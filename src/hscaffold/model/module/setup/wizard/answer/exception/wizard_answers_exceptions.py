from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWizardAnswersException(SEInvalidModelException):
    """Base class of every exception raised while validating the wizard's answers."""


class SEWizardAnswersInvalidAiTools(SEInvalidWizardAnswersException):
    """Raised when the ``ai_tools`` of the wizard's answers are invalid."""


class SEWizardAnswersInvalidExtends(SEInvalidWizardAnswersException):
    """Raised when the ``extends`` of the wizard's answers is invalid."""


class SEWizardAnswersInvalidFromInterview(SEInvalidWizardAnswersException):
    """Raised when the ``from_interview`` keys of the wizard's answers are invalid."""


class SEWizardAnswersInvalidLanguages(SEInvalidWizardAnswersException):
    """Raised when the ``languages`` of the wizard's answers are invalid."""
