from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTaskPartnersException(SEInvalidModelException):
    """Exception raised when an invalid TaskPartners is provided."""


class SETaskPartnersInvalidPartners(SEInvalidTaskPartnersException):
    """Exception raised when an invalid ``partners`` is provided."""


class SETaskPartnersInvalidTaskId(SEInvalidTaskPartnersException):
    """Exception raised when an invalid ``task_id`` is provided."""


class SETaskPartnersSelfPartner(SEInvalidTaskPartnersException):
    """Exception raised when a task is one of its own partners."""
