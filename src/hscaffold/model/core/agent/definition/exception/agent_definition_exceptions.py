from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentDefinitionException(SEInvalidModelException):
    """Exception raised when an invalid AgentDefinition is provided."""


class SEAgentDefinitionInvalidDescription(SEInvalidAgentDefinitionException):
    """Exception raised when an invalid ``description`` is provided."""


class SEAgentDefinitionInvalidHandoff(SEInvalidAgentDefinitionException):
    """Exception raised when an invalid ``handoff`` is provided."""


class SEAgentDefinitionInvalidInstructions(SEInvalidAgentDefinitionException):
    """Exception raised when an invalid ``instructions`` is provided."""


class SEAgentDefinitionInvalidKind(SEInvalidAgentDefinitionException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEAgentDefinitionInvalidTier(SEInvalidAgentDefinitionException):
    """Exception raised when an invalid ``tier`` is provided."""


class SEAgentDefinitionInvalidTools(SEInvalidAgentDefinitionException):
    """Exception raised when an invalid ``tools`` is provided."""


class SEAgentDefinitionWritingTools(SEInvalidAgentDefinitionException):
    """Exception raised when a reading kind of agent is given a writing tool."""
