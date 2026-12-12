from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CredentialName(StrEnum):
    """Name of a credential, one per service the engine signs in to.

    Attributes:
        BITBUCKET: The Bitbucket token.
        GITHUB: The GitHub token.
        GITLAB: The GitLab token.
        JIRA: The Jira token.
    """

    BITBUCKET = "bitbucket"
    GITHUB = "github"
    GITLAB = "gitlab"
    JIRA = "jira"


@unique
class CredentialSource(StrEnum):
    """Where a credential was read from.

    Attributes:
        ENVIRONMENT: An environment variable, which overrides the keyring in CI.
        KEYRING: The keyring of the operating system.
    """

    ENVIRONMENT = "environment"
    KEYRING = "keyring"
