from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSandboxGitHostsException(SEInvalidModelException):
    """Exception raised when an invalid SandboxGitHosts is provided."""


class SESandboxGitHostsInvalidHosts(SEInvalidSandboxGitHostsException):
    """Exception raised when the ``hosts`` of a Git host are invalid."""
