from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Type, Union

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from tests.module.lifecycle.doctor.git.stand_in_host import StandInHost


class TeamHost(StandInHost):
    """A Git host adapter whose accounts are what the test told it, and which keeps the calls it received.

    Attributes:
        CAPABILITIES (FrozenSet[GitHostCapability]): The accounts, unless the test left them out.
        CURRENT (Optional[Union[GitAccount, Degradation, SEGitHostError]]): The class-level answer of the credential.
        KNOWN (Dict[str, GitAccount]): The class-level accounts the host knows by login.
        calls (List[str]): The names of the methods called, in order.
    """

    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset({GitHostCapability.ACCOUNTS})
    CURRENT: ClassVar[Optional[Union[GitAccount, Degradation, SEGitHostError]]] = None
    KNOWN: ClassVar[Dict[str, GitAccount]] = {}

    def __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None:
        super().__init__(config, caller, None, logger)
        self.calls: List[str] = []

    @staticmethod
    def holding(
        current: Optional[Union[GitAccount, Degradation, SEGitHostError]] = None,
        known: Optional[Dict[str, GitAccount]] = None,
        accounts: bool = True,
    ) -> Type[TeamHost]:
        """Make the class a registry builds, giving the account of the credential and the accounts it knows."""
        capabilities = frozenset({GitHostCapability.ACCOUNTS}) if accounts else frozenset()
        return type(
            "ScenarioTeamHost",
            (TeamHost,),
            {"CURRENT": current, "KNOWN": dict(known or {}), "CAPABILITIES": capabilities},
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def current_account(self) -> Union[GitAccount, Degradation]:
        self.calls.append("current_account")
        if isinstance(self.CURRENT, SEGitHostError):
            raise self.CURRENT
        if self.CURRENT is None:
            raise NotImplementedError
        return self.CURRENT

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        self.calls.append("find_account")
        return self.KNOWN.get(handle)
