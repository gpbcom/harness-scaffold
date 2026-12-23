from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool


class StandInLookup(AdapterLookup):
    """A lookup that hands back the stand-in Git host and project tool.

    Attributes:
        host (StandInHost): The Git host it gives.
        tool (StandInTool): The project tool it gives.
        asked (List[str]): The name of each adapter asked for, ``git-host`` or ``project-tool``.
    """

    def __init__(self, host: StandInHost, tool: StandInTool) -> None:
        """Create the lookup.

        Args:
            host (StandInHost): The Git host.
            tool (StandInTool): The project tool.
        """
        super().__init__()
        self.host = host
        self.tool = tool
        self.asked: List[str] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    def git_host(self, config: HarnessConfig, caller: GitCaller = GitCaller.AGENT) -> StandInHost:
        """Give the stand-in Git host.

        Args:
            config (HarnessConfig): The configuration, not read.
            caller (GitCaller): Who calls, not read.

        Returns:
            StandInHost: The host.
        """
        self.asked.append("git-host")
        return self.host

    def project_tool(self, config: HarnessConfig, mapping: Optional[ColumnMapping] = None) -> StandInTool:
        """Give the stand-in project tool.

        Args:
            config (HarnessConfig): The configuration, not read.
            mapping (Optional[ColumnMapping]): The mapping, not read.

        Returns:
            StandInTool: The tool.
        """
        self.asked.append("project-tool")
        return self.tool
