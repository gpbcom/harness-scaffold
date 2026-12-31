from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import Callable, Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.engine.managed.agent.agent import AgentPackResolver
from hscaffold.engine.managed.layer.exception import (
    SEPackLayerBaseMissingError,
    SEPackLayerBaseRangeError,
    SEPackLayerChangeError,
    SEPackLayerControlError,
    SEPackLayerLoopError,
    SEPackLayerTooDeepError,
    SEPackLayerUnreadableError,
)
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin

Writer = Callable[[str, Dict[str, JsonValue]], Path]


class TestAgentPackResolver:
    ENGINE_VERSION = "1.0.0"

    def extension(
        self, name: str, extends: str, changes: List[Dict[str, JsonValue]], version: str = "1.0.0"
    ) -> Dict[str, JsonValue]:
        return {"name": name, "version": version, "engine": ">=0", "extends": extends, "changes": [*changes]}

    def append(self, key: str, text: str) -> Dict[str, JsonValue]:
        return {"operation": "append", "key": key, "fields": {"instructions": text}}

    def change(self, key: str, fields: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        return {"operation": "change", "key": key, "fields": fields}

    def resolver(self, root: Path, engine_version: Optional[str] = ENGINE_VERSION) -> AgentPackResolver:
        return AgentPackResolver(root, engine_version=engine_version)

    def definition(self, pack: AgentPack, kind: AgentKind) -> AgentDefinition:
        found = pack.agent(kind)
        assert found is not None
        return found

    def pin_planner(self, root: Path, instructions: str) -> None:
        store = PackStore(root)
        folder = store.folder(PackKind.AGENT, "house")
        (folder / "agent").mkdir(parents=True)
        text = (
            "---\n"
            "description: Plans the work of the team. Use when a ticket needs a plan.\n"
            "tier: strong\n"
            "tools: [read, search]\n"
            "handoff: The plan of the team.\n"
            "---\n"
            f"{instructions}\n"
        )
        (folder / "agent" / "planner.md").write_text(text, encoding="utf-8")
        pin = PackPin(
            kind=PackKind.AGENT,
            name="house",
            source="https://example.com/house.git",
            version="1.0.0",
            engine=">=0.1",
            signature=PackPin.UNSIGNED,
            hash=store.hash_of(folder),
        )
        lock = PackLockFile()
        lock.write(root, lock.read(root).with_pin(pin))

    def test_the_team_folder_is_under_the_project_settings(self, project_root: Path) -> None:
        assert AgentPackResolver.TEAM_FOLDER_PARTS == (".hscaffold", "agent-packs")
        assert AgentPackResolver.SUFFIX == ".yaml"
        assert self.resolver(project_root).team_folder() == project_root / ".hscaffold" / "agent-packs"

    def test_a_project_without_a_team_folder_has_no_team_extension(self, project_root: Path) -> None:
        assert self.resolver(project_root).team() == []

    def test_a_project_without_a_team_folder_resolves_unchanged(self, project_root: Path) -> None:
        assert self.resolver(project_root).resolve() == AgentPackFile().read()

    def test_a_team_folder_without_a_yaml_file_resolves_unchanged(self, project_root: Path) -> None:
        folder = project_root / ".hscaffold" / "agent-packs"
        folder.mkdir(parents=True)
        (folder / "README.md").write_text("The team's agent packs.\n", encoding="utf-8")
        resolver = self.resolver(project_root)
        assert resolver.team() == []
        assert resolver.resolve() == AgentPackFile().read()

    def test_the_team_extensions_are_read_sorted_by_name(self, project_root: Path, write_extension: Writer) -> None:
        write_extension("zulu", self.extension("zulu", "default@>=1,<2", []))
        write_extension("alpha", self.extension("alpha", "zulu@>=1,<2", []))
        team = self.resolver(project_root).team()
        assert [extension.name for extension in team] == ["alpha", "zulu"]
        assert [extension.extends.name for extension in team] == ["zulu", "default"]

    def test_an_extension_of_default_changes_a_tier_and_appends_instructions(
        self, project_root: Path, write_extension: Writer
    ) -> None:
        changes = [self.change("planner", {"tier": "light"}), self.append("implementer", "Follow the team's way.")]
        write_extension("acme", self.extension("acme", "default@>=1,<2", changes))
        default = AgentPackFile().read()
        resolved = self.resolver(project_root).resolve()
        planner = self.definition(resolved, AgentKind.PLANNER)
        implementer = self.definition(resolved, AgentKind.IMPLEMENTER)
        shipped = self.definition(default, AgentKind.IMPLEMENTER)
        assert planner.tier == AgentTier.LIGHT
        assert planner.instructions == self.definition(default, AgentKind.PLANNER).instructions
        assert implementer.instructions == f"{shipped.instructions}\n\nFollow the team's way."
        assert resolved.kinds == default.kinds
        untouched = {AgentKind.PLANNER, AgentKind.IMPLEMENTER}
        assert [agent for agent in resolved.agents if agent.kind not in untouched] == [
            agent for agent in default.agents if agent.kind not in untouched
        ]

    def test_an_extension_is_applied_over_the_pinned_packs(self, project_root: Path, write_extension: Writer) -> None:
        self.pin_planner(project_root, "House planner.")
        write_extension("acme", self.extension("acme", "default@>=1,<2", [self.append("planner", "Team planner.")]))
        planner = self.definition(self.resolver(project_root).resolve(), AgentKind.PLANNER)
        assert planner.instructions == "House planner.\n\nTeam planner."

    def test_a_chain_of_two_extensions_is_applied_from_the_deepest_base_up(
        self, project_root: Path, write_extension: Writer
    ) -> None:
        write_extension("zulu", self.extension("zulu", "default@>=1,<2", [self.append("implementer", "First.")]))
        write_extension("alpha", self.extension("alpha", "zulu@>=1,<2", [self.append("implementer", "Second.")]))
        shipped = self.definition(AgentPackFile().read(), AgentKind.IMPLEMENTER)
        implementer = self.definition(self.resolver(project_root).resolve(), AgentKind.IMPLEMENTER)
        assert implementer.instructions == f"{shipped.instructions}\n\nFirst.\n\nSecond."

    def test_a_chain_of_three_extensions_is_applied(self, project_root: Path, write_extension: Writer) -> None:
        write_extension("one", self.extension("one", "default@>=1,<2", [self.append("implementer", "One.")]))
        write_extension("two", self.extension("two", "one@>=1,<2", [self.append("implementer", "Two.")]))
        write_extension("three", self.extension("three", "two@>=1,<2", [self.append("implementer", "Three.")]))
        implementer = self.definition(self.resolver(project_root).resolve(), AgentKind.IMPLEMENTER)
        assert implementer.instructions.endswith("\n\nOne.\n\nTwo.\n\nThree.")

    def test_the_team_resolved_pack_is_read_once(self, project_root: Path, write_extension: Writer) -> None:
        write_extension("acme", self.extension("acme", "default@>=1,<2", [self.append("planner", "Team.")]))
        resolver = self.resolver(project_root)
        assert resolver.resolve() is resolver.resolve()

    @pytest.mark.parametrize(
        ("bases", "error"),
        [
            ({"one": "two", "two": "one"}, SEPackLayerLoopError),
            ({"one": "one"}, SEPackLayerLoopError),
            ({"one": "default", "two": "one", "three": "two", "four": "three"}, SEPackLayerTooDeepError),
            ({"one": "ghost"}, SEPackLayerBaseMissingError),
            ({"one": "default", "two": "default"}, SEPackLayerChangeError),
        ],
        ids=["loop", "extends-itself", "too-deep", "missing-base", "not-one-chain"],
    )
    def test_extensions_that_do_not_make_a_chain_are_refused(
        self,
        project_root: Path,
        write_extension: Writer,
        bases: Dict[str, str],
        error: Type[Exception],
    ) -> None:
        for name, base in bases.items():
            write_extension(name, self.extension(name, f"{base}@>=1,<2", [self.append("implementer", name)]))
        with pytest.raises(error):
            self.resolver(project_root).resolve()

    def test_a_range_that_holds_the_engine_version_is_accepted(
        self, project_root: Path, write_extension: Writer
    ) -> None:
        write_extension("acme", self.extension("acme", "default@>=2,<3", [self.append("planner", "Team.")]))
        planner = self.definition(self.resolver(project_root, "2.4.0").resolve(), AgentKind.PLANNER)
        assert planner.instructions.endswith("\n\nTeam.")

    def test_a_range_that_excludes_the_engine_version_is_refused(
        self, project_root: Path, write_extension: Writer
    ) -> None:
        write_extension("acme", self.extension("acme", "default@>=2,<3", [self.append("planner", "Team.")]))
        with pytest.raises(SEPackLayerBaseRangeError):
            self.resolver(project_root, "3.0.0").resolve()

    def test_without_an_engine_version_the_installed_one_is_used(
        self, project_root: Path, write_extension: Writer
    ) -> None:
        installed = re.match(r"\d+(?:\.\d+)*", PackageVersion().read())
        assert installed is not None
        extends = f"default@=={installed.group(0)}"
        write_extension("acme", self.extension("acme", extends, [self.append("planner", "Team.")]))
        planner = self.definition(self.resolver(project_root, None).resolve(), AgentKind.PLANNER)
        assert planner.instructions.endswith("\n\nTeam.")

    @pytest.mark.parametrize("kind", ["planner", "reviewer"])
    @pytest.mark.parametrize("tool", ["edit", "shell", "write"])
    def test_a_writing_tool_given_to_a_reading_kind_is_refused(
        self, project_root: Path, write_extension: Writer, kind: str, tool: str
    ) -> None:
        changes = [self.change(kind, {"tools": ["read", tool]})]
        write_extension("acme", self.extension("acme", "default@>=1,<2", changes))
        with pytest.raises(SEPackLayerControlError):
            self.resolver(project_root).resolve()

    @pytest.mark.parametrize(
        "content",
        [b"name: [unclosed\n", b"name: \xff\xfe\n"],
        ids=["not-yaml", "not-utf-8"],
    )
    def test_a_file_that_is_not_utf8_yaml_is_refused(self, project_root: Path, content: bytes) -> None:
        folder = project_root / ".hscaffold" / "agent-packs"
        folder.mkdir(parents=True)
        (folder / "acme.yaml").write_bytes(content)
        with pytest.raises(SEPackLayerUnreadableError):
            self.resolver(project_root).resolve()

    def test_a_file_that_cannot_be_read_is_refused(self, project_root: Path) -> None:
        (project_root / ".hscaffold" / "agent-packs" / "acme.yaml").mkdir(parents=True)
        with pytest.raises(SEPackLayerUnreadableError):
            self.resolver(project_root).team()

    @pytest.mark.parametrize(
        "content",
        [
            b"",
            b"- acme\n",
            b"name: acme\nversion: 1.0.0\nextends: default@>=1\n",
            b"name: acme\nversion: 1.0.0\nengine: '>=0'\nextends: default@>=1\nunknown: true\n",
            b"name: other\nversion: 1.0.0\nengine: '>=0'\nextends: default@>=1\n",
        ],
        ids=["empty", "a-list", "no-engine", "unknown-key", "name-is-not-the-stem"],
    )
    def test_an_invalid_file_is_refused(self, project_root: Path, content: bytes) -> None:
        folder = project_root / ".hscaffold" / "agent-packs"
        folder.mkdir(parents=True)
        (folder / "acme.yaml").write_bytes(content)
        with pytest.raises(SEPackLayerChangeError):
            self.resolver(project_root).resolve()
