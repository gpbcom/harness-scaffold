from __future__ import annotations

# First-party imports
from tests.contracts.language_packs.fakes.fake_language_pack import FakeLanguagePack


class IncompleteLanguagePack:
    """Builds language pack classes that miss exactly one operation, so that one builder stands in for twelve fakes."""

    def without(self, operation: str) -> type:
        """Return a plain class named after the missing operation, with every other operation of the fake."""
        body = {"INTERFACE_VERSION": "1"}
        for name in FakeLanguagePack.OPERATIONS:
            if name != operation:
                body[name] = getattr(FakeLanguagePack, name)
        return type(f"Without_{operation}", (), body)
