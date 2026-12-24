from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel


class GitHubAnswer(GitHubGraphqlModel):
    """Base of the answer to one GraphQL document: its ``data`` object.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document, the PascalCase name of its ``.graphql`` file,
            set by each subclass.

    Notes:
        - ``GitHubApiClient.graphql`` sends the document ``answer.DOCUMENT`` and builds the answer from the ``data``
          object.
    """

    DOCUMENT: ClassVar[str] = ""
