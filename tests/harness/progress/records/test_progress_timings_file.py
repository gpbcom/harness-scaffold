"""``progress.py timings --write --file`` writes the timings into the file given, not the main checkout's (TKT-10).

A harness worktree that measures finished tickets again (the P0 figures, once each API call was counted once) writes
its own copy of their ``PROGRESS.md``: the main checkout holds the running tickets and is never touched.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from tests.harness.progress.records.helpers import PROGRESS, SCRIPT


class TestProgressTimingsFile:
    def test_the_timings_go_between_the_markers_of_the_file_given(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        path.write_text(PROGRESS + "\n<!-- timings -->\nold figures\n<!-- /timings -->\n", encoding="utf-8")
        config = tmp_path / "config"
        config.mkdir()
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "timings", "--ticket", "T9.08", "--write", "--file", str(path)],
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
            env={**os.environ, "CLAUDE_CONFIG_DIR": str(config)},
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == f"wrote {path}"
        text = path.read_text(encoding="utf-8")
        assert "old figures" not in text
        assert "<!-- timings -->\nNo workflow run found for T9.08.\n<!-- /timings -->" in text
        assert text.startswith(PROGRESS)

    def test_a_missing_file_starts_with_the_ticket_heading(self, tmp_path: Path) -> None:
        path = tmp_path / "PROGRESS.md"
        config = tmp_path / "config"
        config.mkdir()
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "timings", "--ticket", "T9.08", "--write", "--file", str(path)],
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
            env={**os.environ, "CLAUDE_CONFIG_DIR": str(config)},
        )
        assert result.returncode == 0, result.stderr
        text = path.read_text(encoding="utf-8")
        assert text.startswith("# 🎫 T9.08: Progress\n")
        assert "## ⏱️ Timings" in text
