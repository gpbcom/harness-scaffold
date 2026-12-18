from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPanelAskException(SEInvalidModelException):
    """Exception raised when an invalid PanelAsk is provided."""


class SEPanelAskInvalidRecordText(SEInvalidPanelAskException):
    """Exception raised when an invalid ``record_text`` is provided."""


class SEPanelAskInvalidRole(SEInvalidPanelAskException):
    """Exception raised when an invalid ``role`` is provided."""


class SEPanelAskInvalidTechnique(SEInvalidPanelAskException):
    """Exception raised when an invalid ``technique`` is provided."""


class SEPanelAskInvalidTopicId(SEInvalidPanelAskException):
    """Exception raised when an invalid ``topic_id`` is provided."""


class SEPanelAskNoAuthor(SEInvalidPanelAskException):
    """Exception raised when an ask has neither or both of ``role`` and ``technique``."""
