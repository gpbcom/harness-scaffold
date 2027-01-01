from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.content.content import PackContentFile
from hscaffold.extension.registry.source.exception import (
    SEPackSourceClashError,
    SEPackSourceContentError,
    SEPackSourceLayoutError,
    SEPackSourceNotNeutralError,
    SEPackSourceReadError,
)
from hscaffold.extension.registry.source.manifest.manifest import PackManifestFile
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.vendor.vendor import VendorCatalog
from tests.extension.registry.source.content.helpers import (
    HOOKS,
    SERVERS,
    Files,
    build,
    hook_files,
    listed,
    pin,
    server_files,
    skill_files,
    skill_text,
)

VENDOR = "acmecoder"


class TestPackContentFile:
    @pytest.fixture
    def content(self) -> PackContentFile:
        return PackContentFile(manifests=PackManifestFile(vendors=VendorCatalog(tools=[VENDOR])))

    def test_the_kinds_are_the_three_data_kinds(self) -> None:
        kinds = (PackKind("hook"), PackKind("mcp-server"), PackKind("skill"))

        assert kinds == PackContentFile.KINDS

    def test_a_skill_pack_gives_its_skills(self, content: PackContentFile, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", skill_files())
        pinned = pin("skill")

        read = content.read(pinned, folder, listed(folder))

        assert read.pin == pinned
        assert [skill.name for skill in read.skills] == ["audit", "deploy"]
        assert read.hooks == []
        assert read.servers == []

    def test_a_hook_pack_gives_its_hooks(self, content: PackContentFile, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", hook_files())
        pinned = pin("hook")

        read = content.read(pinned, folder, listed(folder))

        assert read.pin == pinned
        assert [hook.name for hook in read.hooks] == ["lint-edited"]
        assert read.skills == []
        assert read.servers == []

    def test_a_server_pack_gives_its_servers(self, content: PackContentFile, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", server_files())
        pinned = pin("mcp-server")

        read = content.read(pinned, folder, listed(folder))

        assert read.pin == pinned
        assert [server.name for server in read.servers] == ["docs-search"]
        assert read.skills == []
        assert read.hooks == []

    @pytest.mark.parametrize("kind", ["agent", "rule", "workflow"])
    def test_a_pin_of_another_kind_is_refused(self, content: PackContentFile, tmp_path: Path, kind: str) -> None:
        folder = build(tmp_path / "pack", hook_files())

        with pytest.raises(SEPackSourceContentError):
            content.read(pin(kind), folder, listed(folder))

    @pytest.mark.parametrize(
        ("kind", "files", "extra"),
        [
            ("skill", skill_files, "skills/deploy/run.sh"),
            ("hook", hook_files, "bin/tool"),
            ("mcp-server", server_files, "server.py"),
        ],
    )
    def test_a_file_outside_the_layout_is_refused(
        self, content: PackContentFile, tmp_path: Path, kind: str, files: Callable[[], Files], extra: str
    ) -> None:
        folder = build(tmp_path / "pack", {**files(), extra: "echo ok\n"})

        with pytest.raises(SEPackSourceLayoutError):
            content.read(pin(kind), folder, listed(folder))

    @pytest.mark.parametrize(
        ("kind", "files", "name", "text"),
        [
            ("skill", skill_files, "skills/deploy/SKILL.md", skill_text("deploy", body=f"Ask {VENDOR}.")),
            ("hook", hook_files, "hooks.yaml", HOOKS.replace("ruff check .", f"{VENDOR} --check")),
            ("mcp-server", server_files, "servers.yaml", SERVERS.replace("[search]", f"[{VENDOR}]")),
        ],
    )
    def test_a_pack_that_names_a_vendor_word_is_refused(
        self, content: PackContentFile, tmp_path: Path, kind: str, files: Callable[[], Files], name: str, text: str
    ) -> None:
        folder = build(tmp_path / "pack", {**files(), name: text})

        with pytest.raises(SEPackSourceNotNeutralError):
            content.read(pin(kind), folder, listed(folder))

    @pytest.mark.parametrize(
        ("kind", "name", "text"),
        [
            ("skill", "skills/deploy/SKILL.md", "no front matter\n"),
            ("hook", "hooks.yaml", "hooks: []\n"),
            ("mcp-server", "servers.yaml", "just text\n"),
        ],
    )
    def test_invalid_content_is_refused(
        self, content: PackContentFile, tmp_path: Path, kind: str, name: str, text: str
    ) -> None:
        folder = build(tmp_path / "pack", {name: text})

        with pytest.raises(SEPackSourceContentError):
            content.read(pin(kind), folder, listed(folder))

    @pytest.mark.parametrize(
        ("kind", "name", "text"),
        [
            ("skill", "skills/ticket-plan/SKILL.md", skill_text("ticket-plan")),
            ("hook", "hooks.yaml", HOOKS.replace("lint-edited", "guard-git")),
            ("hook", "hooks.yaml", HOOKS.replace("ruff check .", "hscaffold hook disable guard-git")),
            ("mcp-server", "servers.yaml", SERVERS.replace("docs-search\n", "hscaffold-docs\n")),
        ],
    )
    def test_a_clash_with_the_harness_is_refused(
        self, content: PackContentFile, tmp_path: Path, kind: str, name: str, text: str
    ) -> None:
        folder = build(tmp_path / "pack", {name: text})

        with pytest.raises(SEPackSourceClashError):
            content.read(pin(kind), folder, listed(folder))

    def test_a_listed_file_that_cannot_be_read_is_refused(self, content: PackContentFile, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", hook_files())
        names = listed(folder)
        (folder / "hooks.yaml").unlink()

        with pytest.raises(SEPackSourceReadError):
            content.read(pin("hook"), folder, names)
