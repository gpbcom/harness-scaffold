from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from tests.contract.git.host.fake.host import FakeGitHost


class IncompleteGitHost:
    """Builds Git host classes that miss exactly one operation, so that one builder stands for every such fake."""

    def without(self, operation: str) -> type:
        """Return a plain class named after the missing operation, with every other operation of the fake."""
        guarded = (*GitHostAdapter.RESERVED_OPERATIONS, *GitHostAdapter.LONG_LIVED_OPERATIONS)
        names = [*GitHostAdapter.OPERATIONS, *(f"_{name}" for name in guarded), "CAPABILITIES"]
        missing = {operation, f"_{operation}"}
        body = {"INTERFACE_VERSION": GitHostAdapter.INTERFACE_VERSION, "ID": FakeGitHost.ID}
        for name in names:
            if name not in missing:
                body[name] = getattr(FakeGitHost, name)
        return type(f"Without_{operation}", (), body)
