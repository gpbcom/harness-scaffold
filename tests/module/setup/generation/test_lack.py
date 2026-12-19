from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar, Dict, Tuple

import yaml

from hscaffold.module.setup.generation.generation import SetupGeneration
from tests.e2e.generation.helpers import ENGINE_VERSION, plain_console, require, roots, write_config


class TestGenerationLack:
    SKIPPED: ClassVar[Dict[str, str]] = {
        "generic install": "no command is declared, nothing is installed.",
        "generic format": "no command is declared, files are left as they are.",
        "generic typecheck": "no command is declared, the check is skipped.",
    }

    def _generate(self, tmp_path: Path) -> Tuple[int, str]:
        require("git")
        scope_roots = roots(tmp_path)
        path = write_config(scope_roots.project, languages=["generic"])
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["languages"] = [
            {
                "id": "generic",
                "commands": {
                    "lint": {"command": "go vet ./...", "working-folder": "."},
                    "test": {"command": "go test ./..."},
                },
            }
        ]
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        console, stream = plain_console()
        code = asyncio.run(SetupGeneration(scope_roots, ENGINE_VERSION, console=console).generate())
        return code, " ".join(stream.getvalue().split())

    def test_a_project_whose_only_language_is_generic_is_generated_with_exit_code_zero(self, tmp_path: Path) -> None:
        code, _ = self._generate(tmp_path)
        assert code == 0

    def test_the_done_screen_shows_each_undeclared_command_as_skipped_with_its_replacement(
        self, tmp_path: Path
    ) -> None:
        _, text = self._generate(tmp_path)
        assert "Skipped" in text
        for title, reason in self.SKIPPED.items():
            assert f"{title}: {reason}" in text

    def test_a_declared_command_is_not_shown_as_skipped(self, tmp_path: Path) -> None:
        _, text = self._generate(tmp_path)
        assert "generic lint:" not in text
        assert "generic test:" not in text
