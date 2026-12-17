from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class GitHost(StrEnum):
    """The Git hosts the engine knows.

    Attributes:
        GITHUB (str): GitHub.
        GITLAB (str): GitLab.
        BITBUCKET (str): Bitbucket.
        PLAIN (str): A plain Git remote with no host features.
    """

    GITHUB = "github"
    GITLAB = "gitlab"
    BITBUCKET = "bitbucket"
    PLAIN = "plain"
