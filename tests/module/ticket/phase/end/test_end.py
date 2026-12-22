from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.phase.end.end import PhaseEnd
from hscaffold.module.ticket.phase.exception import SETicketPhaseGraphFailed, SETicketPhaseNotDone
from tests.module.ticket.phase.end.helpers import (
    BRANCH,
    a_draw_command,
    a_facts,
    a_project,
    a_reader,
    a_writing,
    git,
)


class TestPhaseEnd:
    def test_a_done_phase_draws_the_graphs_and_returns_the_writing_code(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        writing = a_writing(ExitCode.FAILURE)
        step = PhaseEnd(root, reader=a_reader(a_facts()), writing=writing, command=a_draw_command(tmp_path))

        code = asyncio.run(step.end_phase("P5"))

        changed = git(root, "show", "--name-only", "--format=", BRANCH).splitlines()
        assert code == ExitCode.FAILURE
        assert writing.calls == ["P5"]  # type: ignore[attr-defined]
        assert changed
        assert all(".graphify" in path for path in changed)
        assert git(root, "rev-parse", "--abbrev-ref", "HEAD") == "develop"

    def test_a_second_end_makes_no_new_commit_and_still_writes(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        writing = a_writing(ExitCode.SUCCESS)
        step = PhaseEnd(root, reader=a_reader(a_facts()), writing=writing, command=a_draw_command(tmp_path))
        asyncio.run(step.end_phase("P5"))
        first = git(root, "rev-parse", BRANCH)

        code = asyncio.run(step.end_phase("P5"))

        assert code == ExitCode.SUCCESS
        assert git(root, "rev-parse", BRANCH) == first
        assert writing.calls == ["P5", "P5"]  # type: ignore[attr-defined]

    def test_a_phase_with_a_ticket_not_done_is_refused(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        writing = a_writing(ExitCode.SUCCESS)
        step = PhaseEnd(root, reader=a_reader(a_facts(done=False)), writing=writing, command=a_draw_command(tmp_path))

        with pytest.raises(SETicketPhaseNotDone):
            asyncio.run(step.end_phase("P5"))

        assert git(root, "branch", "--list", BRANCH) == ""
        assert writing.calls == []  # type: ignore[attr-defined]

    def test_a_failing_draw_command_stops_before_the_writing(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        writing = a_writing(ExitCode.SUCCESS)
        command = a_draw_command(tmp_path, failing=True)
        step = PhaseEnd(root, reader=a_reader(a_facts()), writing=writing, command=command)

        with pytest.raises(SETicketPhaseGraphFailed):
            asyncio.run(step.end_phase("P5"))

        assert writing.calls == []  # type: ignore[attr-defined]
