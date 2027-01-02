from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidThrottleSlotException(SEInvalidModelException):
    """Base class of every exception raised while validating a throttle slot."""


class SEThrottleSlotInvalidForced(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``forced`` is provided."""


class SEThrottleSlotInvalidRepository(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``repository`` is provided."""


class SEThrottleSlotInvalidRun(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``run`` is provided."""


class SEThrottleSlotInvalidSlotId(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``slot_id`` is provided."""


class SEThrottleSlotInvalidTakenAt(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``taken_at`` is provided."""


class SEThrottleSlotInvalidTask(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``task`` is provided."""


class SEThrottleSlotInvalidWaitReason(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``wait_reason`` is provided."""


class SEThrottleSlotInvalidWaited(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``waited_s`` is provided."""


class SEThrottleSlotInvalidWarning(SEInvalidThrottleSlotException):
    """Exception raised when an invalid ``warning`` is provided."""
