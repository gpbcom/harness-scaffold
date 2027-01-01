from __future__ import annotations

# Standard library imports
from typing import Callable, Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.content.content import PackContentFile
from hscaffold.extension.registry.source.exception import (
    SEPackSourceClashError,
    SEPackSourceLayoutError,
    SEPackSourceNotNeutralError,
)
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from tests.contract.ai.content.helpers import hook_files, server_files, skill_files

SCRIPT = "#!/bin/sh\necho run\n"


class TestPackRefusalContract:
    @pytest.mark.parametrize(
        ("kind", "files", "script"),
        [
            ("skill", skill_files(), "skills/release-notes/run.sh"),
            ("hook", hook_files(), "run.py"),
            ("mcp-server", server_files(), "bin/serve"),
        ],
    )
    def test_a_pack_carrying_a_script_is_refused_naming_the_file(
        self,
        kind: str,
        files: Dict[str, str],
        script: str,
        preview_pack: Callable[[str, Dict[str, str]], PackPreview],
        packs: PackSource,
    ) -> None:
        with pytest.raises(SEPackSourceLayoutError, match=script):
            preview_pack(kind, {**files, script: SCRIPT})
        assert packs.pinned() == []

    @pytest.mark.parametrize("command", ["hscaffold hook guard-git", "hscaffold hook notify --tool none"])
    def test_a_hook_that_calls_the_engine_is_refused_as_a_clash(
        self, command: str, preview_pack: Callable[[str, Dict[str, str]], PackPreview], packs: PackSource
    ) -> None:
        preview = preview_pack("hook", hook_files(command=command))
        with pytest.raises(SEPackSourceClashError):
            PackContentFile().read(preview.pin, preview.checkout, preview.files)
        packs.discard(preview)
        assert packs.pinned() == []

    @pytest.mark.parametrize(
        ("kind", "files"),
        [
            ("skill", skill_files("Ask Claude to write the notes.")),
            ("hook", hook_files(command="codex --check")),
            ("mcp-server", {"servers.yaml": "servers:\n  - name: docs\n    command: gemini-cli\n"}),
        ],
    )
    def test_a_pack_that_names_a_vendor_is_refused(
        self,
        kind: str,
        files: Dict[str, str],
        preview_pack: Callable[[str, Dict[str, str]], PackPreview],
        packs: PackSource,
    ) -> None:
        with pytest.raises(SEPackSourceNotNeutralError):
            preview_pack(kind, files)
        assert packs.pinned() == []
