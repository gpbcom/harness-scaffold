from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceLayoutError, SEPackSourceReadError
from hscaffold.extension.registry.source.layout.layout import PackLayout
from hscaffold.model.extension.registry.source.enums import PackKind
from tests.extension.registry.source.content.helpers import (
    Files,
    build,
    hook_files,
    listed,
    server_files,
    skill_files,
)


class TestPackLayout:
    @pytest.mark.parametrize(
        ("kind", "files"),
        [("skill", skill_files), ("hook", hook_files), ("mcp-server", server_files)],
    )
    def test_a_clean_pack_passes(self, tmp_path: Path, kind: str, files: Callable[[], Files]) -> None:
        folder = build(tmp_path / "pack", files())

        PackLayout().check(PackKind(kind), folder, listed(folder))

    @pytest.mark.parametrize(
        ("kind", "files", "name", "content"),
        [
            ("skill", skill_files, "skills/deploy/run.sh", "echo ok\n"),
            ("skill", skill_files, "skills/deploy/run.py", "print('ok')\n"),
            ("skill", skill_files, "skills/deploy/run.txt", "run me\n"),
            ("skill", skill_files, "skills/deploy/start.md", "#!/bin/sh\necho ok\n"),
            ("skill", skill_files, "skills/deploy/binary.md", b"text\x00more\n"),
            ("skill", skill_files, "skills/deploy/latin.md", b"caf\xe9\n"),
            ("skill", skill_files, "skills/stray.md", "# Stray\n"),
            ("skill", skill_files, "bin/tool", "tool\n"),
            ("skill", skill_files, "hooks.yaml", "hooks: []\n"),
            ("hook", hook_files, "run.sh", "echo ok\n"),
            ("hook", hook_files, "check.py", "print('ok')\n"),
            ("hook", hook_files, "bin/tool", b"\x7fELF\x00\x01"),
            ("hook", hook_files, "README.md", "#!/usr/bin/env python3\n"),
            ("hook", hook_files, "docs/README.md", "# Nested\n"),
            ("hook", hook_files, "servers.yaml", "servers: []\n"),
            ("mcp-server", server_files, "server.py", "print('ok')\n"),
            ("mcp-server", server_files, "hooks.yaml", "hooks: []\n"),
            ("mcp-server", server_files, "servers.yaml", b"servers: \x00\n"),
        ],
    )
    def test_a_script_a_binary_or_a_file_outside_the_layout_is_refused_naming_it(
        self, tmp_path: Path, kind: str, files: Callable[[], Files], name: str, content: Union[str, bytes]
    ) -> None:
        folder = build(tmp_path / "pack", {**files(), name: content})

        with pytest.raises(SEPackSourceLayoutError) as caught:
            PackLayout().check(PackKind(kind), folder, listed(folder))

        assert name in caught.value.cause

    def test_the_first_refused_file_in_sorted_order_is_named(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", {**hook_files(), "zz.sh": "echo ok\n", "aa.sh": "echo ok\n"})

        with pytest.raises(SEPackSourceLayoutError) as caught:
            PackLayout().check(PackKind("hook"), folder, list(reversed(listed(folder))))

        assert "aa.sh" in caught.value.cause
        assert "zz.sh" not in caught.value.cause

    def test_a_skill_folder_without_a_skill_file_is_refused(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", {**skill_files(), "skills/orphan/notes.md": "# Notes\n"})

        with pytest.raises(SEPackSourceLayoutError) as caught:
            PackLayout().check(PackKind("skill"), folder, listed(folder))

        assert "orphan" in caught.value.cause

    def test_a_listed_file_that_cannot_be_read_is_refused(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", hook_files())
        names = listed(folder)
        (folder / "hooks.yaml").unlink()

        with pytest.raises(SEPackSourceReadError):
            PackLayout().check(PackKind("hook"), folder, names)

    @pytest.mark.parametrize("kind", ["agent", "catalogue", "language", "rule", "workflow"])
    def test_another_kind_of_pack_passes_unchecked(self, tmp_path: Path, kind: str) -> None:
        folder = build(tmp_path / "pack", {"tools/check.py": "print('ok')\n", "run.sh": "#!/bin/sh\n"})

        PackLayout().check(PackKind(kind), folder, listed(folder))

    @pytest.mark.parametrize("kind", ["skill", "hook", "mcp-server"])
    @pytest.mark.parametrize("name", ["hscaffold-pack.yaml", "README.md", "LICENSE", "LICENCE"])
    def test_every_data_kind_allows_the_common_files(self, kind: str, name: str) -> None:
        assert PackLayout().allowed(PackKind(kind), name) is True

    @pytest.mark.parametrize(
        ("kind", "name", "expected"),
        [
            ("skill", "skills/deploy/SKILL.md", True),
            ("skill", "skills/deploy/notes.md", True),
            ("skill", "skills/deploy/reference/steps.md", True),
            ("skill", "skills/deploy/run.txt", False),
            ("skill", "skills/deploy/run.sh", False),
            ("skill", "skills/SKILL.md", False),
            ("skill", "notes.md", False),
            ("skill", "bin/tool", False),
            ("skill", "hooks.yaml", False),
            ("hook", "hooks.yaml", True),
            ("hook", "servers.yaml", False),
            ("hook", "sub/hooks.yaml", False),
            ("hook", "sub/README.md", False),
            ("hook", "skills/deploy/SKILL.md", False),
            ("mcp-server", "servers.yaml", True),
            ("mcp-server", "hooks.yaml", False),
            ("mcp-server", "sub/servers.yaml", False),
            ("mcp-server", "server.py", False),
        ],
    )
    def test_allowed_follows_the_layout_of_the_kind(self, kind: str, name: str, expected: bool) -> None:
        assert PackLayout().allowed(PackKind(kind), name) is expected
