from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional
from urllib.parse import quote

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch


class BitbucketBranches:
    """List and delete the branches of a Bitbucket repository.

    Attributes:
        OPERATION_LIST (ClassVar[str]): The operation named when branches are listed.
        OPERATION_DELETE (ClassVar[str]): The operation named when a branch is deleted.
        api (BitbucketApi): The client of the Bitbucket Cloud API.
        logger (Logger): Logger of the class.

    Notes:
        - The long-lived branch guard is the base adapter's (``check_branch``), and is not repeated here.
    """

    OPERATION_LIST: ClassVar[str] = "list_branches"
    OPERATION_DELETE: ClassVar[str] = "delete_branch"

    def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None:
        """Create the branch reader.

        Args:
            api (BitbucketApi): The client of the Bitbucket Cloud API.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.api = api
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def branches(self) -> List[GitBranch]:
        """List every branch of the repository.

        Returns:
            List[GitBranch]: Each branch with its last commit.
        """
        path = self.api.repository_path(self.OPERATION_LIST, "refs/branches")
        found: List[GitBranch] = []
        for value in self.api.pages(self.OPERATION_LIST, path):
            if not isinstance(value, dict):
                self.logger.warning("Skipped a branch that is not an object.")
                continue
            name = value.get("name")
            target = value.get("target")
            commit = target.get("hash") if isinstance(target, dict) else None
            if not isinstance(name, str):
                self.logger.warning("Skipped a branch with no name.")
                continue
            found.append(GitBranch(name=name, commit=commit if isinstance(commit, str) else None))
        self.logger.info("Listed %d branches.", len(found))
        return found

    def remove(self, name: str) -> None:
        """Delete one branch.

        Args:
            name (str): The name of the branch.
        """
        path = self.api.repository_path(self.OPERATION_DELETE, f"refs/branches/{quote(name, safe='/')}")
        self.api.request(self.OPERATION_DELETE, "DELETE", path)
        self.logger.info("Deleted the branch %s.", name)
