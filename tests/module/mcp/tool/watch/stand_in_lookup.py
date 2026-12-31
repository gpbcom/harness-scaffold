from __future__ import annotations

# Standard library imports
from typing import List, Optional, Type

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping


class StandInLookup(AdapterLookup):
    """A lookup that refuses every call for a host or a project tool, and records that it was asked."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: List[str] = []

    def _refuse(self, operation: str) -> AssertionError:
        self.calls.append(operation)
        return AssertionError(f"No host may be called, but {operation} was.")

    def git_host_class(self, config: HarnessConfig) -> Type[GitHostAdapter]:
        raise self._refuse("git_host_class")

    def git_host(self, config: HarnessConfig, caller: GitCaller = GitCaller.AGENT) -> GitHostAdapter:
        raise self._refuse("git_host")

    def project_tool(self, config: HarnessConfig, mapping: Optional[ColumnMapping] = None) -> ProjectToolAdapter:
        raise self._refuse("project_tool")
