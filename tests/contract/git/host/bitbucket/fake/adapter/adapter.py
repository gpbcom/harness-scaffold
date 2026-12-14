from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.adapter.git.bitbucket.api.api import BitbucketApi
from hscaffold.adapter.git.bitbucket.bitbucket import BitbucketAdapter
from hscaffold.credential.store import CredentialStore
from hscaffold.model.config.git.config import GitConfig
from hscaffold.model.git.enums import GitCaller


class RecordedBitbucketHost(BitbucketAdapter):
    SITE_URL: ClassVar[str] = "http://127.0.0.1:9"
    TOKEN: ClassVar[str] = "recorded-bitbucket-token"

    def __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None:
        api = BitbucketApi(
            repository="acme/demo",
            site=self.SITE_URL,
            store=CredentialStore(environment={"HSCAFFOLD_BITBUCKET_TOKEN": self.TOKEN}),
            attempts=3,
        )
        super().__init__(config, caller, api=api, logger=logger)
