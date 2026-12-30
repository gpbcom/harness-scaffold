from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, Tuple

import pytest

import hscaffold


class TestRunTemplateInstructions:
    TEMPLATES: ClassVar[Path] = Path(hscaffold.__file__).parent / "conf" / "templates" / "ticket" / "run"
    SCRATCH: ClassVar[str] = (
        "Write every scratch file only in your own worktree or in the run's temporary folder "
        "that the engine sets as TMPDIR, TEMP and TMP, and never in the folder of the session that started you."
    )
    BACKGROUND: ClassVar[str] = (
        "When a check ran past its time or was killed, report it and never start it again in the background. "
        "The done check runs it again."
    )
    PLACEHOLDERS: ClassVar[Dict[str, Tuple[str, ...]]] = {
        "worker.md": ("agent", "ticket", "task", "title", "brief", "files", "done-when", "interface", "instruction"),
        "integrator.md": ("ticket", "task", "title", "patch", "owners"),
    }

    @pytest.mark.parametrize("name", ["worker.md", "integrator.md"])
    @pytest.mark.parametrize("sentence", [SCRATCH, BACKGROUND], ids=["scratch-files", "no-background-restart"])
    def test_a_run_template_holds_the_instruction_on_a_line_of_its_own(self, name: str, sentence: str) -> None:
        text = (self.TEMPLATES / name).read_text(encoding="utf-8")
        assert sentence in [line.strip().removeprefix("- ") for line in text.splitlines()]

    @pytest.mark.parametrize(
        ("name", "placeholder"),
        [(name, placeholder) for name, placeholders in PLACEHOLDERS.items() for placeholder in placeholders],
    )
    def test_a_run_template_keeps_its_placeholder(self, name: str, placeholder: str) -> None:
        text = (self.TEMPLATES / name).read_text(encoding="utf-8")
        assert "{{" + placeholder + "}}" in text
