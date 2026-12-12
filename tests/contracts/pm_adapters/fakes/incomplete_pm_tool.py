from __future__ import annotations

# First-party imports
from hscaffold.adapters.pm.project_tool import ProjectToolAdapter
from tests.contracts.pm_adapters.fakes.fake_pm_tool import FakePmToolAdapter


class IncompletePmTool:
    """Builds project-management classes that miss exactly one operation, so that one builder stands in for many."""

    def without(self, operation: str) -> type:
        """Return a plain class named after the missing operation, with every other operation of the fake."""
        body = {"ID": f"without-{operation}", "INTERFACE_VERSION": "1"}
        for name in ProjectToolAdapter.OPERATIONS:
            if name != operation:
                body[name] = getattr(FakePmToolAdapter, name)
        return type(f"Without_{operation}", (), body)
