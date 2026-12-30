from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.agent.exception import SEAgentPackFileInvalid
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.engine.managed.agent.agent import AgentPackResolver
from hscaffold.extension.registry.source.exception import SEPackSourceLockError
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class TestAgentPackResolver:
    def agent_text(self, instructions: str) -> str:
        return (
            "---\n"
            "description: Plans the work of the team. Use when a ticket needs a plan.\n"
            "tier: strong\n"
            "tools: [read, search]\n"
            "handoff: The plan of the team.\n"
            "---\n"
            f"{instructions}\n"
        )

    def write_pack(self, root: Path, name: str, instructions: Dict[str, str], kind: PackKind = PackKind.AGENT) -> None:
        store = PackStore(root)
        folder = store.folder(kind, name)
        (folder / "agent").mkdir(parents=True)
        for agent, text in instructions.items():
            (folder / "agent" / f"{agent}.md").write_text(self.agent_text(text), encoding="utf-8")
        pin = PackPin(
            kind=kind,
            name=name,
            source=f"https://example.com/{name}.git",
            version="1.0.0",
            engine=">=0.1",
            signature=PackPin.UNSIGNED,
            hash=store.hash_of(folder),
        )
        lock = PackLockFile()
        lock.write(root, lock.read(root).with_pin(pin))

    def test_a_project_without_a_lock_file_has_no_pinned_agent_pack(self, tmp_path: Path) -> None:
        assert AgentPackResolver(tmp_path).pinned() == []

    def test_a_project_without_a_lock_file_resolves_to_the_default_pack(self, tmp_path: Path) -> None:
        assert AgentPackResolver(tmp_path).resolve() == AgentPackFile().read()

    def test_the_pinned_agent_packs_are_read_from_the_store_in_lock_order(self, tmp_path: Path) -> None:
        self.write_pack(tmp_path, "zulu", {"reviewer": "Zulu reviewer."})
        self.write_pack(tmp_path, "alpha", {"planner": "Alpha planner."})
        packs = AgentPackResolver(tmp_path).pinned()
        assert [pack.name for pack in packs] == ["alpha", "zulu"]
        assert [pack.kinds for pack in packs] == [[AgentKind.PLANNER], [AgentKind.REVIEWER]]
        assert packs[0].agents[0].instructions == "Alpha planner."

    def test_a_pinned_pack_of_another_kind_is_not_an_agent_pack(self, tmp_path: Path) -> None:
        self.write_pack(tmp_path, "house", {"planner": "Not an agent pack."}, kind=PackKind.RULE)
        resolver = AgentPackResolver(tmp_path)
        assert resolver.pinned() == []
        assert resolver.resolve() == AgentPackFile().read()

    def test_a_pinned_pack_replaces_the_kinds_it_holds_and_leaves_the_others(self, tmp_path: Path) -> None:
        self.write_pack(tmp_path, "team", {"planner": "Team planner."})
        default = AgentPackFile().read()
        resolved = AgentPackResolver(tmp_path).resolve()
        planner = resolved.agent(AgentKind.PLANNER)
        assert planner is not None
        assert planner.instructions == "Team planner."
        assert planner.tier == AgentTier.STRONG
        assert resolved.name == default.name
        assert resolved.kinds == default.kinds
        assert [agent for agent in resolved.agents if agent.kind != AgentKind.PLANNER] == [
            agent for agent in default.agents if agent.kind != AgentKind.PLANNER
        ]

    def test_a_kind_the_default_pack_lacks_is_left_out(self, tmp_path: Path) -> None:
        self.write_pack(tmp_path, "team", {"scribe": "Team scribe."})
        assert AgentPackResolver(tmp_path).resolve() == AgentPackFile().read()

    def test_a_later_pinned_pack_wins_over_an_earlier_one(self, tmp_path: Path) -> None:
        self.write_pack(tmp_path, "beta", {"planner": "Beta planner."})
        self.write_pack(tmp_path, "alpha", {"planner": "Alpha planner.", "implementer": "Alpha implementer."})
        resolved = AgentPackResolver(tmp_path).resolve()
        planner = resolved.agent(AgentKind.PLANNER)
        implementer = resolved.agent(AgentKind.IMPLEMENTER)
        assert planner is not None
        assert implementer is not None
        assert planner.instructions == "Beta planner."
        assert implementer.instructions == "Alpha implementer."

    def test_the_resolved_pack_is_read_once(self, tmp_path: Path) -> None:
        resolver = AgentPackResolver(tmp_path)
        assert resolver.resolve() is resolver.resolve()

    def test_a_pinned_pack_with_an_invalid_file_is_refused(self, tmp_path: Path) -> None:
        store = PackStore(tmp_path)
        folder = store.folder(PackKind.AGENT, "team")
        (folder / "agent").mkdir(parents=True)
        (folder / "agent" / "planner.md").write_text("No front matter.\n", encoding="utf-8")
        pin = PackPin(
            kind=PackKind.AGENT,
            name="team",
            source="https://example.com/team.git",
            version="1.0.0",
            engine=">=0.1",
            signature=PackPin.UNSIGNED,
            hash=store.hash_of(folder),
        )
        lock = PackLockFile()
        lock.write(tmp_path, lock.read(tmp_path).with_pin(pin))
        with pytest.raises(SEAgentPackFileInvalid):
            AgentPackResolver(tmp_path).resolve()

    def test_a_pinned_pack_changed_after_its_pin_is_refused(self, tmp_path: Path) -> None:
        self.write_pack(tmp_path, "team", {"planner": "Team planner."})
        path = PackStore(tmp_path).folder(PackKind.AGENT, "team") / "agent" / "planner.md"
        path.write_text(self.agent_text("Changed by hand."), encoding="utf-8")
        with pytest.raises(SEPackSourceLockError):
            AgentPackResolver(tmp_path).resolve()
