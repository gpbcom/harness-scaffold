from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest
from typer.testing import CliRunner, Result

# First-party imports
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.pack import PackCommand
from hscaffold.model.extension.registry.source.enums import PackKind
from tests.module.lifecycle.pack.install.install.helpers import SKILL_PACK, pin_of, skill_pack
from tests.module.rule.pack.project import RulePackProject


class TestPackCommand:
    ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}

    def _invoke(self, arguments: List[str]) -> Result:
        application = HscaffoldCommand().application()
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=self.ENVIRONMENT, input="")

    def test_the_pack_help_lists_add_update_and_remove(self) -> None:
        result = self._invoke([PackCommand.NAME, "--help"])
        assert result.exit_code == 0
        for expected in ("add", "update", "remove"):
            assert expected in result.output

    def test_adding_a_skill_pack_with_yes_pins_it_and_removing_it_unpins_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        source = skill_pack(RulePackProject.trust(tmp_path, monkeypatch))
        project = RulePackProject(tmp_path / "project")
        monkeypatch.chdir(project.root)
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        added = self._invoke(["pack", "add", "skill", source.url, "--yes"])
        assert added.exit_code == 0, added.output
        assert pin_of(project, PackKind.SKILL, SKILL_PACK) is not None
        removed = self._invoke(["pack", "remove", "skill", SKILL_PACK, "--yes"])
        assert removed.exit_code == 0, removed.output
        assert pin_of(project, PackKind.SKILL, SKILL_PACK) is None
