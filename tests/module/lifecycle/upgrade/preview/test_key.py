from __future__ import annotations

from typing import List

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview
from tests.module.lifecycle.tty import TtyProbe


def shown_switch(paths: List[str]) -> List[str]:
    probe = TtyProbe(interactive=False)
    UpgradePreview("upgrade", TerminalConsole(probe=probe)).display_key_switch(paths)
    return probe.output.getvalue().splitlines()


class TestUpgradePreviewKeySwitch:
    @pytest.mark.parametrize(
        "paths",
        [[".codex/config.toml"], [".mcp.json", ".codex/config.toml", "opencode.json"]],
    )
    def test_one_line_per_path_is_printed_in_order(self, paths: List[str]) -> None:
        lines = shown_switch(paths)
        assert len(lines) == len(paths)
        for path, line in zip(paths, lines, strict=True):
            assert path in line
            assert "key by key" in line
            assert "kept" in line

    def test_nothing_is_printed_for_no_path(self) -> None:
        assert shown_switch([]) == []
