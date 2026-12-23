from __future__ import annotations

from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from tests.e2e.qa.replay.replay.helpers import BUILD, a_project, a_replay, a_report
from tests.e2e.qa.replay.replay.stand_in_tool import StandInTool


class TestItem:
    def test_a_filed_item_replays_the_script_of_its_fingerprint_and_is_only_read(self, tmp_path: Path) -> None:
        project = a_project(tmp_path / "project")
        fingerprint = a_report().fingerprint
        tool = StandInTool(fingerprint)
        code, lines = a_replay(project, item="42", adapter=tool)
        assert code == ExitCode.FAILURE
        assert f"Reproduced {fingerprint} on build {BUILD}." in lines
        assert "Failed: The new line is refused (UC-A1-04)" in lines
        assert tool.reads == ["42"]
        assert tool.calls == []
