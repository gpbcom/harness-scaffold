from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Tuple

import pytest

from hscaffold.module.ticket.finish.fixup.exception import (
    SETicketFixupCheckFailed,
    SETicketFixupNotFinished,
    SETicketFixupPathHeld,
    SETicketFixupPathUnchanged,
    SETicketFixupRefused,
    SETicketFixupRemoteMoved,
    SETicketFixupSubjectEmpty,
)
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from tests.module.ticket.done.check.fixed_pack_set import FixedPackSet
from tests.module.ticket.done.check.stand_in_pack import StandInPack
from tests.module.ticket.finish.finish.helpers import BRANCH
from tests.module.ticket.finish.fixup.fixup.helpers import (
    FIXED,
    a_finished,
    a_fixup,
    close_the_pull_request,
    delete_the_remote_branch,
    heads,
    merge_the_ticket,
    push_from_clone,
    write_fix,
)
from tests.module.ticket.finish.stand_in_host import StandInHost
from tests.module.ticket.run.helpers import a_console, a_task


class TestTicketFixupRefusal:
    @pytest.mark.parametrize("held", [FIXED, "tests/"])
    def test_a_path_held_by_another_open_ticket_is_refused(self, tmp_path: Path, held: str) -> None:
        root, _, host = a_finished(tmp_path)
        other = TicketPlanFile(root / "docs" / "tickets" / "T1.02")
        other.write("Other ticket", [a_task("K01", files=[held])])
        other.approve()
        write_fix(root)
        before = heads(root)
        pushes = len(host.pushes)
        with pytest.raises(SETicketFixupPathHeld) as raised:
            asyncio.run(a_fixup(root, host).execute())
        assert FIXED in raised.value.cause
        assert "T1.02" in raised.value.cause
        assert heads(root) == before
        assert len(host.pushes) == pushes

    @pytest.mark.parametrize("paths", [("README.md",), (FIXED, "README.md")])
    def test_a_path_with_no_change_is_refused(self, tmp_path: Path, paths: Tuple[str, ...]) -> None:
        root, _, host = a_finished(tmp_path)
        write_fix(root)
        before = heads(root)
        pushes = len(host.pushes)
        with pytest.raises(SETicketFixupPathUnchanged) as raised:
            asyncio.run(a_fixup(root, host, paths=paths).execute())
        assert "README.md" in raised.value.cause
        assert heads(root) == before
        assert len(host.pushes) == pushes

    def test_no_path_at_all_is_refused(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        before = heads(root)
        pushes = len(host.pushes)
        with pytest.raises(SETicketFixupPathUnchanged):
            asyncio.run(a_fixup(root, host, paths=()).execute())
        assert heads(root) == before
        assert len(host.pushes) == pushes

    def test_a_failing_done_check_is_refused(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        write_fix(root, text="x = 1\n# planted error\n")
        before = heads(root)
        pushes = len(host.pushes)
        with pytest.raises(SETicketFixupCheckFailed):
            asyncio.run(a_fixup(root, host, packs=FixedPackSet([StandInPack()])).execute())
        assert heads(root) == before
        assert len(host.pushes) == pushes

    @pytest.mark.parametrize("finish_off", [merge_the_ticket, delete_the_remote_branch, close_the_pull_request])
    def test_a_ticket_that_is_not_finished_on_an_open_pull_request_is_refused(
        self, tmp_path: Path, finish_off: Callable[[Path, StandInHost], None]
    ) -> None:
        root, _, host = a_finished(tmp_path)
        write_fix(root)
        finish_off(root, host)
        before = heads(root)
        pushes = len(host.pushes)
        with pytest.raises(SETicketFixupNotFinished):
            asyncio.run(a_fixup(root, host).execute())
        assert heads(root) == before
        assert len(host.pushes) == pushes

    def test_a_remote_branch_moved_by_another_clone_is_refused_before_any_push(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        local = heads(root)["local"]
        moved = push_from_clone(root, BRANCH, {"elsewhere.txt": "elsewhere\n"})
        write_fix(root)
        pushes = len(host.pushes)
        with pytest.raises(SETicketFixupRemoteMoved):
            asyncio.run(a_fixup(root, host).execute())
        assert heads(root) == {"local": local, "origin": moved}
        assert len(host.pushes) == pushes

    def test_a_process_started_for_an_agent_is_refused(self, tmp_path: Path) -> None:
        root, _, host = a_finished(tmp_path)
        write_fix(root)
        before = heads(root)
        pushes = len(host.pushes)
        console = a_console({PushApprovalGate.AGENT_VARIABLE: "1"})
        with pytest.raises(SETicketFixupRefused):
            asyncio.run(a_fixup(root, host, console=console).execute())
        assert heads(root) == before
        assert len(host.pushes) == pushes

    @pytest.mark.parametrize("subject", ["", "   "])
    def test_a_blank_subject_is_refused(self, tmp_path: Path, subject: str) -> None:
        root, _, host = a_finished(tmp_path)
        write_fix(root)
        before = heads(root)
        pushes = len(host.pushes)
        with pytest.raises(SETicketFixupSubjectEmpty):
            asyncio.run(a_fixup(root, host, subject=subject).execute())
        assert heads(root) == before
        assert len(host.pushes) == pushes
