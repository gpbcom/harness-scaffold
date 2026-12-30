from __future__ import annotations

from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner


class TestEnums:
    def test_the_manifest_owners_are_engine_and_team(self) -> None:
        assert [owner.value for owner in ManifestOwner] == ["engine", "team"]

    def test_the_members_are_named_after_their_values(self) -> None:
        assert ManifestOwner.ENGINE == "engine"
        assert ManifestOwner.TEAM == "team"
