from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.board.exception import SEBoardConfigRefused, SEBoardModuleOff
from hscaffold.module.board.flow import BoardFlow

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
"""


class TestBoardFlow:
    def _project(self, root: Path, modules: str = "") -> None:
        (root / "harness.yaml").write_text(HARNESS_YAML + modules, encoding="utf-8")

    def test_harness_loads_a_valid_file(self, tmp_path: Path) -> None:
        self._project(tmp_path, "modules:\n  board: true\n")

        config = BoardFlow(tmp_path).harness()

        assert config.project.name == "demo"
        assert config.modules.board is True

    def test_a_file_with_no_board_key_is_accepted(self, tmp_path: Path) -> None:
        self._project(tmp_path)

        assert BoardFlow(tmp_path).harness().modules.board is True

    def test_a_missing_file_is_refused_with_its_cause(self, tmp_path: Path) -> None:
        with pytest.raises(SEBoardConfigRefused) as raised:
            BoardFlow(tmp_path).harness()

        assert raised.value.__cause__ is not None

    @pytest.mark.parametrize("content", ["project: [unclosed", "project:\n  name: demo\n"])
    def test_an_unparsable_or_invalid_file_is_refused_with_its_cause(self, tmp_path: Path, content: str) -> None:
        (tmp_path / "harness.yaml").write_text(content, encoding="utf-8")

        with pytest.raises(SEBoardConfigRefused) as raised:
            BoardFlow(tmp_path).harness()

        assert raised.value.__cause__ is not None

    def test_a_module_that_is_off_is_refused(self, tmp_path: Path) -> None:
        self._project(tmp_path, "modules:\n  board: false\n")

        with pytest.raises(SEBoardModuleOff):
            BoardFlow(tmp_path).harness()

    def test_the_configuration_file_is_pinned(self) -> None:
        assert BoardFlow.CONFIG_FILE == "harness.yaml"
