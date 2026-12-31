from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import ClassVar, Dict, FrozenSet, List, Mapping, Optional, Type, Union

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from tests.module.lifecycle.doctor.git.stand_in_host import StandInHost


class PeopleHost(StandInHost):
    """A Git host adapter that knows some accounts, whose current account is told, and that records its calls.

    Attributes:
        CAPABILITIES (FrozenSet[GitHostCapability]): ``ACCOUNTS``, or none for a host with no accounts.
        ACCOUNTS (Dict[str, Union[GitAccount, Degradation]]): What ``find_account`` gives for each handle it knows.
        CURRENT (Optional[Union[GitAccount, Degradation, SEGitHostError]]): What ``current_account`` gives or raises.
        FIND_ERROR (Optional[SEGitHostError]): The error ``find_account`` raises, if any.
        CALLS (List[str]): The calls received, one ``<operation>`` or ``<operation>:<handle>`` each.
        calls (List[str]): The calls received by this host.
    """

    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset({GitHostCapability.ACCOUNTS})
    ACCOUNTS: ClassVar[Dict[str, Union[GitAccount, Degradation]]] = {}
    CURRENT: ClassVar[Optional[Union[GitAccount, Degradation, SEGitHostError]]] = None
    FIND_ERROR: ClassVar[Optional[SEGitHostError]] = None
    CALLS: ClassVar[List[str]] = []

    def __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None:
        super().__init__(config, caller, None, logger)
        self.calls = self.CALLS

    @staticmethod
    def build(
        accounts: Optional[Mapping[str, Union[GitAccount, Degradation]]] = None,
        current: Optional[Union[GitAccount, Degradation, SEGitHostError]] = None,
        find_error: Optional[SEGitHostError] = None,
        with_accounts: bool = True,
    ) -> Type[PeopleHost]:
        """Make a class a registry or a test builds with the host's two arguments, with its own record of calls."""
        capabilities = frozenset({GitHostCapability.ACCOUNTS}) if with_accounts else frozenset()
        return type(
            "ScenarioPeopleHost",
            (PeopleHost,),
            {
                "CAPABILITIES": capabilities,
                "ACCOUNTS": dict(accounts or {}),
                "CURRENT": current,
                "FIND_ERROR": find_error,
                "CALLS": [],
            },
        )

    def _no_accounts(self, operation: str) -> Degradation:
        return Degradation(
            operation=operation,
            reason="The Git host has no accounts.",
            instead="Say who you are with hscaffold whoami --set.",
        )

    async def check_access(self) -> Union[GitAccess, Degradation]:
        self.calls.append("check_access")
        if isinstance(self.CURRENT, SEGitHostError):
            raise self.CURRENT
        account = self.CURRENT if isinstance(self.CURRENT, GitAccount) else GitAccount(login="octocat")
        needed = ["repo", "workflow"]
        return GitAccess(account=account, scopes=needed, needed_scopes=needed)

    async def current_account(self) -> Union[GitAccount, Degradation]:
        self.calls.append("current_account")
        if GitHostCapability.ACCOUNTS not in self.CAPABILITIES:
            return self._no_accounts("current_account")
        if isinstance(self.CURRENT, SEGitHostError):
            raise self.CURRENT
        if self.CURRENT is None:
            return self._no_accounts("current_account")
        return self.CURRENT

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        self.calls.append(f"find_account:{handle}")
        if GitHostCapability.ACCOUNTS not in self.CAPABILITIES:
            return self._no_accounts("find_account")
        if self.FIND_ERROR is not None:
            raise self.FIND_ERROR
        return self.ACCOUNTS.get(handle)
