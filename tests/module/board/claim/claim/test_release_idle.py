from __future__ import annotations

# Standard library imports
import asyncio
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable, Dict, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.module.board.claim.claim import TicketClaim
from hscaffold.module.board.claim.file.file import ClaimFile
from tests.module.board.claim.stand_in_tool import StandInTool


class TestReleaseIdle:
    def test_a_claim_idle_past_the_idle_days_is_released_with_a_line_naming_the_person(
        self,
        project: Path,
        tool: StandInTool,
        now: datetime,
        claim_as: Callable[..., TicketClaim],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        capsys.readouterr()
        later = now + timedelta(days=8)
        assert asyncio.run(claim_as("ben", at=later, idle_days=7).release_idle()) == ExitCode.SUCCESS
        captured = capsys.readouterr()
        line = next(text for text in (captured.out + captured.err).splitlines() if "ana" in text)
        assert "T9.98" in line
        assert asyncio.run(tool.assignee("item-98")) is None
        assert ClaimFile(project).read().of("T9.98") is None

    def test_a_recent_progress_file_keeps_the_claim(
        self, project: Path, tool: StandInTool, now: datetime, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        later = now + timedelta(days=8)
        progress = project / "docs" / "tickets" / "T9.98" / "PROGRESS.md"
        progress.parent.mkdir(parents=True)
        progress.write_text("# Progress\n", encoding="utf-8")
        stamp = (later - timedelta(days=1)).timestamp()
        os.utime(progress, (stamp, stamp))
        assert asyncio.run(claim_as("ben", at=later, idle_days=7).release_idle()) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) == asyncio.run(tool.find_account("ana-pm"))
        assert [claim.person for claim in ClaimFile(project).read().claims] == ["ana"]

    def test_zero_idle_days_never_releases(
        self, project: Path, tool: StandInTool, now: datetime, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        later = now + timedelta(days=400)
        assert asyncio.run(claim_as("ben", at=later, idle_days=0).release_idle()) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) == asyncio.run(tool.find_account("ana-pm"))
        assert [claim.person for claim in ClaimFile(project).read().claims] == ["ana"]

    @pytest.mark.parametrize("change", [{"column": TicketState.IN_REVIEW}, {"pull_request": "12"}])
    def test_an_item_in_review_or_with_a_pull_request_is_never_released(
        self,
        project: Path,
        tool: StandInTool,
        now: datetime,
        claim_as: Callable[..., TicketClaim],
        change: Dict[str, Union[TicketState, str]],
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        held = next(item for item in asyncio.run(tool.list_items()) if item.tool_id == "item-98")
        tool.add_item(held.model_copy(update=change))
        later = now + timedelta(days=30)
        assert asyncio.run(claim_as("ben", at=later, idle_days=7).release_idle()) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) == asyncio.run(tool.find_account("ana-pm"))
        assert [claim.person for claim in ClaimFile(project).read().claims] == ["ana"]

    def test_the_released_claimant_claims_it_again(
        self, project: Path, tool: StandInTool, now: datetime, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        later = now + timedelta(days=8)
        asyncio.run(claim_as("ben", at=later, idle_days=7).release_idle())
        assert asyncio.run(claim_as("ana", at=later).take(["T9.98"])) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) == asyncio.run(tool.find_account("ana-pm"))
        assert [claim.person for claim in ClaimFile(project).read().claims] == ["ana"]
