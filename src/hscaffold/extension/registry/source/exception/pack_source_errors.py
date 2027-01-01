from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEPackSourceError(SEError):
    """Base class for every error raised while installing a pack from a source."""


class SEPackSourceBaseError(SEPackSourceError):
    """Raised when the base of an extension is not pinned, or is pinned outside its range."""


class SEPackSourceClashError(SEPackSourceError):
    """Raised when a pack hook would replace or disable a harness guard, or a pack takes a name of the harness."""


class SEPackSourceContentError(SEPackSourceError):
    """Raised when a content file of a skill, hook or MCP server pack is missing, unreadable or invalid."""


class SEPackSourceCredentialError(SEPackSourceError):
    """Raised when a source holds a credential."""


class SEPackSourceEngineRangeError(SEPackSourceError):
    """Raised when the engine range of a pack excludes the engine."""


class SEPackSourceIndexError(SEPackSourceError):
    """Raised when an index file is missing or invalid, or holds a name under another kind."""


class SEPackSourceIndexMissingError(SEPackSourceError):
    """Raised when a pack is named without a URL and no index is configured."""


class SEPackSourceIndexNameError(SEPackSourceError):
    """Raised when no index holds a pack name."""


class SEPackSourceIndexUnsignedError(SEPackSourceError):
    """Raised when the tag of an index is unsigned or does not verify."""


class SEPackSourceLayoutError(SEPackSourceError):
    """Raised when a pack holds a script, a binary or a file outside the layout of its kind."""


class SEPackSourceLockError(SEPackSourceError):
    """Raised when the lock is unreadable or invalid, a pin is missing, or the store does not match it."""


class SEPackSourceManifestError(SEPackSourceError):
    """Raised when the manifest of a pack is missing, invalid or of another kind."""


class SEPackSourceNotNeutralError(SEPackSourceError):
    """Raised when a workflow, skill, hook or MCP server pack names a provider, a tool or a model."""


class SEPackSourceReadError(SEPackSourceError):
    """Raised when a pack file or the vendor catalogue cannot be read."""


class SEPackSourceSignatureError(SEPackSourceError):
    """Raised when a signature does not verify."""


class SEPackSourceUnreachableError(SEPackSourceError):
    """Raised when Git cannot reach the source or the version."""


class SEPackSourceUnsignedError(SEPackSourceError):
    """Raised when an unsigned pack is not confirmed by name."""


class SEPackSourceWithdrawnError(SEPackSourceError):
    """Raised when the index entry of a pack is withdrawn."""


class SEPackSourceWriteError(SEPackSourceError):
    """Raised when a write to the store or the lock fails."""
