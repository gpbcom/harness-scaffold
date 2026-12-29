from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.mcp.server.fake.host import RecordingGitHost
from tests.contract.mcp.server.fake.tool import RecordingPmTool


class RecordingLookup(AdapterLookup):
    """A lookup that gives the recording Git host and project tool instead of the configured ones."""

    def __init__(self) -> None:
        super().__init__()
        self.hosts: List[RecordingGitHost] = []
        self.tool = RecordingPmTool()

    def writes(self) -> List[str]:
        """The writing operations called on the project tool and on every Git host given."""
        return [*self.tool.writes, *(name for host in self.hosts for name in host.writes)]

    def git_host(self, config: HarnessConfig, caller: GitCaller = GitCaller.AGENT) -> RecordingGitHost:
        host = RecordingGitHost(config.git, caller)
        self.hosts.append(host)
        return host

    def project_tool(self, config: HarnessConfig, mapping: Optional[ColumnMapping] = None) -> RecordingPmTool:
        return self.tool
