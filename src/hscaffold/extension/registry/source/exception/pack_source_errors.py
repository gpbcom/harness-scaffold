from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEPackSourceError(SEError):
    """Base class for every error raised while installing a pack from a source."""


class SEPackSourceCredentialError(SEPackSourceError):
    """Raised when a source holds a credential."""


class SEPackSourceEngineRangeError(SEPackSourceError):
    """Raised when the engine range of a pack excludes the engine."""


class SEPackSourceLockError(SEPackSourceError):
    """Raised when the lock is unreadable or invalid, a pin is missing, or the store does not match it."""


class SEPackSourceManifestError(SEPackSourceError):
    """Raised when the manifest of a pack is missing, invalid or of another kind."""


class SEPackSourceNotNeutralError(SEPackSourceError):
    """Raised when a workflow pack names a provider, a tool or a model."""


class SEPackSourceReadError(SEPackSourceError):
    """Raised when a pack file or the vendor catalogue cannot be read."""


class SEPackSourceSignatureError(SEPackSourceError):
    """Raised when a signature does not verify."""


class SEPackSourceUnreachableError(SEPackSourceError):
    """Raised when Git cannot reach the source or the version."""


class SEPackSourceUnsignedError(SEPackSourceError):
    """Raised when an unsigned pack is not confirmed by name."""


class SEPackSourceWriteError(SEPackSourceError):
    """Raised when a write to the store or the lock fails."""
