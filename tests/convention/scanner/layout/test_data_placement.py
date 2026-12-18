from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from tests.convention.scanner.layout.data_placement import DataPlacementScanner


class TestDataPlacement:
    def _breaches(self, root: Path, file: str) -> List[str]:
        path = root / "src" / "hscaffold" / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("a: 1\n", encoding="utf-8")
        return DataPlacementScanner(root).breaches()

    def test_a_markdown_file_beside_a_module_is_reported(self, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, "core/notes.md") == [
            "src/hscaffold/core/notes.md is Markdown, so it belongs in src/hscaffold/conf/templates/"
        ]

    def test_a_yaml_file_outside_conf_is_reported(self, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, "core/settings.yaml") == [
            "src/hscaffold/core/settings.yaml is YAML, so it belongs in src/hscaffold/conf/"
        ]

    def test_a_markdown_file_of_conf_outside_templates_is_reported(self, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, "conf/notes.md") == [
            "src/hscaffold/conf/notes.md is Markdown, so it belongs in src/hscaffold/conf/templates/"
        ]

    @pytest.mark.parametrize(
        "file",
        ["core/README.md", "conf/templates/issue/bug.md", "conf/app.yaml", "conf/templates/issue/form.yml"],
    )
    def test_a_file_in_its_place_passes(self, file: str, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, file) == []
