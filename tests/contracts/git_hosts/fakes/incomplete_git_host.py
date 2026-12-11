from __future__ import annotations

# First-party imports
from hscaffold.adapters.git.git_host import GitHostAdapter
from tests.contracts.git_hosts.fakes.fake_git_host import FakeGitHost


class IncompleteGitHost:
    """Builds Git host classes that miss exactly one operation, so that one builder stands in for 27 fakes."""

    def without(self, operation: str) -> type:
        """Return a plain class named after the missing operation, with every other operation of the fake."""
        guarded = (*GitHostAdapter.RESERVED_OPERATIONS, *GitHostAdapter.LONG_LIVED_OPERATIONS)
        names = [*GitHostAdapter.OPERATIONS, *(f"_{name}" for name in guarded), "CAPABILITIES"]
        missing = {operation, f"_{operation}"}
        body = {"INTERFACE_VERSION": "1", "ID": FakeGitHost.ID}
        for name in names:
            if name not in missing:
                body[name] = getattr(FakeGitHost, name)
        return type(f"Without_{operation}", (), body)
