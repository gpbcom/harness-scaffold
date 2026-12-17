from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.ticket.exception import SETicketConfigRefused, SETicketIdInvalid, SETicketModuleOff
from hscaffold.module.ticket.flow import TicketFlow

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
modules:
  tickets: %s
"""


class TestTicketFlow:
    def _project(self, root: Path, tickets: str = "true") -> None:
        (root / "harness.yaml").write_text(HARNESS_YAML % tickets, encoding="utf-8")

    def test_harness_returns_the_configuration(self, tmp_path: Path) -> None:
        self._project(tmp_path)

        config = TicketFlow(tmp_path).harness()

        assert config.project.name == "demo"
        assert config.modules.tickets is True

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketConfigRefused):
            TicketFlow(tmp_path).harness()

    @pytest.mark.parametrize("content", ["project: [unclosed", "project:\n  name: demo\n"])
    def test_an_invalid_file_is_refused(self, tmp_path: Path, content: str) -> None:
        (tmp_path / "harness.yaml").write_text(content, encoding="utf-8")

        with pytest.raises(SETicketConfigRefused):
            TicketFlow(tmp_path).harness()

    def test_a_module_that_is_off_is_refused(self, tmp_path: Path) -> None:
        self._project(tmp_path, tickets="false")

        with pytest.raises(SETicketModuleOff):
            TicketFlow(tmp_path).harness()

    @pytest.mark.parametrize("text", ["T5.06", "  T5.06\n", "T12.34"])
    def test_a_valid_id_is_returned_stripped(self, tmp_path: Path, text: str) -> None:
        assert TicketFlow(tmp_path).ticket_id(text) == text.strip()

    @pytest.mark.parametrize("text", ["", "5.06", "T5.6", "T5.061", "t5.06", "T5.06 x", "T5-06", "../T5.06"])
    def test_a_bad_id_is_refused(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SETicketIdInvalid):
            TicketFlow(tmp_path).ticket_id(text)

    def test_the_folder_of_a_ticket_is_under_the_tickets_folder(self, tmp_path: Path) -> None:
        assert TicketFlow(tmp_path).folder("T5.06") == tmp_path / "docs" / "tickets" / "T5.06"

    def test_relative_is_written_with_slashes(self, tmp_path: Path) -> None:
        flow = TicketFlow(tmp_path)

        assert flow.relative(flow.folder("T5.06") / "TICKET.md") == "docs/tickets/T5.06/TICKET.md"

    def test_the_constants_are_pinned(self) -> None:
        assert TicketFlow.CONFIG_FILE == "harness.yaml"
        assert TicketFlow.TICKETS_FOLDER == "docs/tickets"
        assert TicketFlow.SPECS_FOLDER == "docs/specs"
