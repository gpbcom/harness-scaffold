from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitLabProjectException(SEInvalidModelException):
    """Exception raised when an invalid GitLabProject is provided."""


class SEGitLabProjectInvalidId(SEInvalidGitLabProjectException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGitLabProjectInvalidNamespaceKind(SEInvalidGitLabProjectException):
    """Exception raised when an invalid ``namespace_kind`` is provided."""


class SEGitLabProjectInvalidNamespacePath(SEInvalidGitLabProjectException):
    """Exception raised when an invalid ``namespace_path`` is provided."""


class SEGitLabProjectInvalidPathWithNamespace(SEInvalidGitLabProjectException):
    """Exception raised when an invalid ``path_with_namespace`` is provided."""


class SEGitLabProjectInvalidWebUrl(SEInvalidGitLabProjectException):
    """Exception raised when an invalid ``web_url`` is provided."""
