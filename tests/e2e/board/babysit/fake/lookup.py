from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller


class HostLookup(AdapterLookup):
    """A lookup that gives the stand-in host, whatever the configuration names."""

    def __init__(self, host: GitHostAdapter) -> None:
        super().__init__()
        self.host = host

    def git_host(self, config: HarnessConfig, caller: GitCaller = GitCaller.AGENT) -> GitHostAdapter:
        return self.host
