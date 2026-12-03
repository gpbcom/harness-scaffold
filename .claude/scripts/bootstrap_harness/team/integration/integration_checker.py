from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.contracts.contract_lifecycle import ContractLifecycle
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.integration.integration_json import IntegrationJson
from bootstrap_harness.team.integration.models.exceptions import SETeamIntegrationError
from bootstrap_harness.team.team_git import TeamGit


class IntegrationChecker:
    """What an integration refuses before it creates anything: the contract and the handoffs (BR-F25-23 to 25).

    Attributes:
        APPROVED (str): The state of an approved contract.
        ACCEPTED (str): The state of an accepted handoff.
        INTEGRATED (str): The state of an integrated handoff.
        git (TeamGit): Runs git.
        values (IntegrationJson): The JSON files and the typed reading of their values.
        lifecycle (ContractLifecycle): The lifecycle gate of the work contract.
        logger (Logger): Logger instance.

    Notes:
        The approval is judged by ``ContractLifecycle.gate`` (BR-F25-23): the state, the approval record, its
        version and its digest. A contract marked Approved by hand, or edited after its approval, is refused.
    """

    APPROVED: ClassVar[str] = "Approved"
    ACCEPTED: ClassVar[str] = "Accepted"
    INTEGRATED: ClassVar[str] = "Integrated"

    def __init__(
        self,
        git: Optional[TeamGit] = None,
        values: Optional[IntegrationJson] = None,
        lifecycle: Optional[ContractLifecycle] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the checker.

        Args:
            git (Optional[TeamGit]): Runs git. Defaults to a new one.
            values (Optional[IntegrationJson]): The JSON reader. Defaults to a new one.
            lifecycle (Optional[ContractLifecycle]): The lifecycle gate. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TeamGit()
        self.values = values if values else IntegrationJson()
        self.lifecycle = lifecycle if lifecycle else ContractLifecycle()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def resolve_commit(self, top: Path, commit: str) -> Optional[str]:
        """Return the full sha of a commit.

        Args:
            top (Path): A checkout of the repository.
            commit (str): The commit.

        Returns:
            Optional[str]: The sha, or ``None`` when it is not a commit of the repository.
        """
        self.logger.debug("Return the full sha of a commit.")
        if not commit:
            return None
        code, output = self.git.git(top, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}", check=False)
        return output if code == 0 and output else None

    def check_contract(self, top: Path, contract: JsonTypes.Object, ticket: str) -> str:
        """Refuse a contract that is not approved and unedited or whose starting commit is unknown, and return its sha.

        Args:
            top (Path): A checkout of the repository.
            contract (JsonTypes.Object): The contract.
            ticket (str): The ticket ID.

        Returns:
            str: The full sha of the starting commit.

        Raises:
            SETeamIntegrationError: When the contract is refused.
        """
        text_of = self.values.text_of
        if text_of(contract.get("state")) != self.APPROVED:
            message = (
                f"The contract is {text_of(contract.get('state'))!r}, not {self.APPROVED!r}: "
                "no worker commit is integrated."
            )
            self.logger.error("%s", message)
            raise SETeamIntegrationError(message)
        verdict = self.lifecycle.gate(contract, [], ContractLifecycle.READY)
        if not verdict["may_start"]:
            message = "The contract is not approved as it stands: " + " ".join(
                str(reason) for reason in verdict["reasons"]
            )
            self.logger.error("%s", message)
            raise SETeamIntegrationError(message)
        if contract.get("ticket") != ticket:
            message = f"The contract is for {contract.get('ticket')!r}, not for {ticket}."
            self.logger.error("%s", message)
            raise SETeamIntegrationError(message)
        start = self.resolve_commit(top, text_of(contract.get("starting_commit")))
        if start is None:
            message = f"The starting commit {contract.get('starting_commit')!r} is unknown."
            self.logger.error("%s", message)
            raise SETeamIntegrationError(message)
        return start

    def check_handoffs(
        self, top: Path, contract: JsonTypes.Object, start: str, handoffs: List[Path], roles: List[str]
    ) -> Dict[str, JsonTypes.Object]:
        """Return the handoff of each role, refusing any that BR-F25-25, BR-F25-24 or BR-F25-23 refuse.

        Args:
            top (Path): A checkout of the repository.
            contract (JsonTypes.Object): The contract.
            start (str): The starting commit.
            handoffs (List[Path]): The handoff files.
            roles (List[str]): The roles with tasks.

        Returns:
            Dict[str, JsonTypes.Object]: The handoff of each role.

        Raises:
            SETeamIntegrationError: When a handoff is refused or a role has none.
        """
        text_of = self.values.text_of
        by_role: Dict[str, JsonTypes.Object] = {}
        for path in handoffs:
            handoff = self.values.read(path, "handoff")
            role = text_of(handoff.get("role"))
            if role not in roles:
                message = f"The handoff {path.name} is of the role {role!r}, which has no task."
                self.logger.error("%s", message)
                raise SETeamIntegrationError(message)
            if role in by_role:
                message = f"The role {role!r} has two handoffs."
                self.logger.error("%s", message)
                raise SETeamIntegrationError(message)
            if text_of(handoff.get("state")) not in (self.ACCEPTED, self.INTEGRATED):
                message = f"The handoff of {role!r} is {handoff.get('state')!r}, not {self.ACCEPTED!r}."
                self.logger.error("%s", message)
                raise SETeamIntegrationError(message)
            if self.resolve_commit(top, text_of(handoff.get("starting_commit"))) != start:
                message = f"The handoff of {role!r} starts from another commit than the contract."
                self.logger.error("%s", message)
                raise SETeamIntegrationError(message)
            owner = handoff.get("contract")
            version = owner.get("version") if isinstance(owner, dict) else None
            if version != contract.get("version"):
                message = f"The handoff of {role!r} is of contract version {version!r}, not the current one."
                self.logger.error("%s", message)
                raise SETeamIntegrationError(message)
            for commit in self.values.list_of(handoff.get("commits")):
                if self.resolve_commit(top, text_of(commit)) is None:
                    message = f"The commit {commit!r} of {role!r} is unknown."
                    self.logger.error("%s", message)
                    raise SETeamIntegrationError(message)
            by_role[role] = handoff
        for role in roles:
            if role not in by_role:
                message = f"The role {role!r} has tasks and no handoff."
                self.logger.error("%s", message)
                raise SETeamIntegrationError(message)
        return by_role

    def picks_of(self, top: Path, roles: List[str], by_role: Dict[str, JsonTypes.Object]) -> List[JsonTypes.Object]:
        """Return the commits to pick in order, with their role, full sha and message.

        Args:
            top (Path): A checkout of the repository.
            roles (List[str]): The roles in dependency order.
            by_role (Dict[str, JsonTypes.Object]): The handoff of each role.

        Returns:
            List[JsonTypes.Object]: The picks.
        """
        self.logger.debug("Return the commits to pick in order, with their role, full sha and message.")
        picks: List[JsonTypes.Object] = []
        for role in roles:
            for commit in self.values.list_of(by_role[role].get("commits")):
                sha = self.resolve_commit(top, self.values.text_of(commit)) or ""
                message = self.git.git(top, "log", "-1", "--format=%s", sha)[1]
                picks.append({"role": role, "source_commit": sha, "message": message})
        return picks
