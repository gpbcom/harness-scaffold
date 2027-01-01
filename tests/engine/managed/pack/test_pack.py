from __future__ import annotations

# Standard library imports
import shutil
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.pack.pack import PinnedPacks
from hscaffold.extension.registry.source.exception import SEPackSourceLockError
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind
from tests.engine.managed.pack.helpers import HOOK_PACKS, SERVER_PACK, SERVERS, SKILL_PACKS


class TestPinnedPacks:
    def test_the_contents_are_the_skill_hook_and_server_pins_in_lock_order(self, project: Path) -> None:
        kinds = {PackKind.SKILL, PackKind.HOOK, PackKind.MCP_SERVER}
        expected = [pin for pin in PackSource(project).pinned() if pin.kind in kinds]

        contents = PinnedPacks(project).contents()

        assert [content.pin for content in contents] == expected
        assert PackKind.RULE not in [content.pin.kind for content in contents]

    def test_the_skills_are_paired_with_their_pin(self, project: Path) -> None:
        pairs = PinnedPacks(project).skills()

        assert [(pin.name, skill.name) for pin, skill in pairs] == [
            (pack, name) for pack, names in SKILL_PACKS.items() for name in names
        ]

    def test_the_hooks_are_paired_with_their_pin_in_lock_then_file_order(self, project: Path) -> None:
        pairs = PinnedPacks(project).hooks()

        assert [(pin.name, hook.name) for pin, hook in pairs] == [
            (pack, str(hook["name"])) for pack, hooks in HOOK_PACKS.items() for hook in hooks
        ]

    def test_the_servers_are_paired_with_their_pin(self, project: Path) -> None:
        pairs = PinnedPacks(project).servers()

        assert [(pin.name, server.name) for pin, server in pairs] == [
            (SERVER_PACK, str(server["name"])) for server in SERVERS
        ]

    def test_the_packs_are_read_once(self, project: Path) -> None:
        packs = PinnedPacks(project)
        first = packs.contents()
        shutil.rmtree(project.joinpath(*PackStore.FOLDER_PARTS))

        assert packs.contents() == first
        assert len(packs.skills()) == 3

    def test_a_project_without_a_lock_has_no_pack(self, tmp_path: Path) -> None:
        packs = PinnedPacks(tmp_path)

        assert packs.contents() == []
        assert packs.skills() == []
        assert packs.hooks() == []
        assert packs.servers() == []

    def test_a_store_that_does_not_match_the_lock_is_refused(self, project: Path) -> None:
        folder = PackStore(project).folder(PackKind.SKILL, "docs-skills")
        (folder / "skills" / "check-links" / "SKILL.md").write_bytes(b"changed\n")

        with pytest.raises(SEPackSourceLockError):
            PinnedPacks(project).contents()
