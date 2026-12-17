from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection


class BitbucketRestrictions:
    """Read and write the branch restrictions of a Bitbucket Cloud repository.

    Attributes:
        KIND_APPROVALS (ClassVar[str]): The kind of restriction that requires approvals.
        KIND_BUILDS (ClassVar[str]): The kind of restriction that requires passing builds.
        KIND_FORCE (ClassVar[str]): The kind of restriction that forbids a force push.
        MATCH_KIND (ClassVar[str]): The way a pattern matches branches.
        api (BitbucketApi): The client of the Bitbucket API.
        logger (Logger): Logger of the class.

    Notes:
        - **An unauthorised answer is left to propagate**, as the adapter turns it into a degradation.
    """

    KIND_APPROVALS: ClassVar[str] = "require_approvals_to_merge"
    KIND_BUILDS: ClassVar[str] = "require_passing_builds_to_merge"
    KIND_FORCE: ClassVar[str] = "force"
    MATCH_KIND: ClassVar[str] = "glob"

    def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None:
        """Create the restrictions on one client.

        Args:
            api (BitbucketApi): The client of the Bitbucket API.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.api = api
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _existing(self, operation: str, branch: str) -> List[Dict[str, JsonValue]]:
        """Read the restrictions of one pattern.

        Args:
            operation (str): The operation that reads.
            branch (str): The branch pattern.

        Returns:
            List[Dict[str, JsonValue]]: The restrictions of the pattern, in the host's order.
        """
        values = self.api.pages(
            operation, self.api.repository_path(operation, "branch-restrictions"), {"pattern": branch}
        )
        found = [value for value in values if isinstance(value, dict)]
        self.logger.debug("Found %d restrictions of %s.", len(found), branch)
        return found

    def _write_one(
        self,
        branch: str,
        kind: str,
        value: Optional[int],
        existing: List[Dict[str, JsonValue]],
    ) -> None:
        """Update the restriction of a kind when it exists, and create it otherwise.

        Args:
            branch (str): The branch pattern.
            kind (str): The kind of restriction.
            value (Optional[int]): The value of the restriction, left out when ``None``.
            existing (List[Dict[str, JsonValue]]): The restrictions the pattern already has.
        """
        operation = "set_branch_protection"
        body: Dict[str, JsonValue] = {"kind": kind, "branch_match_kind": self.MATCH_KIND, "pattern": branch}
        if value is not None:
            body["value"] = value
        identifiers = [item.get("id") for item in existing if item.get("kind") == kind]
        path = self.api.repository_path(operation, "branch-restrictions")
        if identifiers:
            self.api.request(operation, "PUT", f"{path}/{identifiers[0]}", body=body)
            self.logger.info("Updated the %s restriction of %s.", kind, branch)
        else:
            self.api.request(operation, "POST", path, body=body)
            self.logger.info("Created the %s restriction of %s.", kind, branch)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_rules(self, branch: str) -> BranchProtection:
        """Read the protection of a branch from its restrictions.

        Args:
            branch (str): The branch pattern.

        Returns:
            BranchProtection: The protection, with the kinds it cannot map as notes.
        """
        approvals = 0
        force_push_allowed = True
        notes: List[str] = []
        for item in self._existing("read_branch_protection", branch):
            kind = str(item.get("kind"))
            value = item.get("value")
            if kind == self.KIND_APPROVALS:
                if isinstance(value, int) and not isinstance(value, bool):
                    approvals = max(approvals, value)
            elif kind == self.KIND_FORCE:
                force_push_allowed = False
            else:
                notes.append(kind if value is None else f"{kind}: {value}")
        self.logger.debug("Mapped the restrictions of %s.", branch)
        return BranchProtection(
            branch=branch,
            required_approvals=approvals,
            force_push_allowed=force_push_allowed,
            notes=notes,
        )

    def write_rules(self, branch: str, rules: BranchProtection) -> None:
        """Write the protection of a branch as restrictions, without creating any twice.

        Args:
            branch (str): The branch pattern.
            rules (BranchProtection): The protection to write.
        """
        existing = self._existing("set_branch_protection", branch)
        if rules.required_approvals > 0:
            self._write_one(branch, self.KIND_APPROVALS, rules.required_approvals, existing)
        if rules.required_checks:
            self._write_one(branch, self.KIND_BUILDS, len(rules.required_checks), existing)
        if not rules.force_push_allowed:
            self._write_one(branch, self.KIND_FORCE, None, existing)
        self.logger.info("Wrote the restrictions of %s.", branch)
