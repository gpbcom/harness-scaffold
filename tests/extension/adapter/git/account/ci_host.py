from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import ClassVar, Dict, List, Optional, Union

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from tests.module.lifecycle.doctor.git.stand_in_host import StandInHost


class CiHost(StandInHost):
    """A stand-in host with a CI of its own, whose credential and known accounts the test chooses.

    Attributes:
        CI_FLAG (str): The variable the stand-in CI sets in a run.
        CI_ACTOR (str): The variable that holds the actor of the stand-in run.
        credential (Union[GitAccount, SEGitHostError]): What reading the credential's account gives or raises.
        known (Dict[str, Union[GitAccount, SEGitHostError]]): The accounts ``find_account`` answers, by handle.
        reads (int): How many times the credential's account was read.
        lookups (List[str]): The handles looked up.
    """

    CI_FLAG: ClassVar[str] = "STAND_IN_CI"
    CI_ACTOR: ClassVar[str] = "STAND_IN_ACTOR"

    def __init__(
        self,
        config: GitConfig,
        credential: Union[GitAccount, SEGitHostError],
        known: Optional[Dict[str, Union[GitAccount, SEGitHostError]]] = None,
        caller: GitCaller = GitCaller.AGENT,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(config, caller, logger=logger)
        self.credential = credential
        self.known: Dict[str, Union[GitAccount, SEGitHostError]] = known if known is not None else {}
        self.reads = 0
        self.lookups: List[str] = []

    async def _read(self) -> GitAccount:
        self.reads += 1
        if isinstance(self.credential, SEGitHostError):
            raise self.credential
        return self.credential

    async def current_account(self) -> Union[GitAccount, Degradation]:
        return await self._verified_account(self._read)

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        self.lookups.append(handle)
        found = self.known.get(handle)
        if isinstance(found, SEGitHostError):
            raise found
        return found
