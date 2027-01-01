from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEProposeError(SEError):
    """Base class for every error raised while proposing an override upwards."""


class SEProposeControlError(SEProposeError):
    """Raised when an override removes one of the person's controls."""


class SEProposeLockedError(SEProposeError):
    """Raised when an override of a key the company locked is proposed to the project."""


class SEProposeNotExtendedError(SEProposeError):
    """Raised when an override is proposed to the company of a project that extends none."""


class SEProposePathError(SEProposeError):
    """Raised when the path of an override is not valid where it is or at the target level."""


class SEProposePublishError(SEProposeError):
    """Raised when the branch or the pull request of a proposal cannot be published."""


class SEProposeScanError(SEProposeError):
    """Raised when the safety scan finds something risky in an override."""


class SEProposeUnreadableError(SEProposeError):
    """Raised when an override cannot be read."""
