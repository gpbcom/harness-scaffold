from __future__ import annotations

import asyncio
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.model.module.board.watch.enums import RoundGate
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.exception import SEWatchRoundHeld
from hscaffold.module.board.watch.fix.fix import FixRoundGate
from hscaffold.module.board.watch.fix.wait.wait import PlanApprovalGate
from tests.core.git.sample_repository import SampleRepository


class TestPlanApprovalGate:
    def a_watch(self, ticket: Optional[str] = "T9.01") -> PullRequestWatch:
        comments = [
            {"id": comment_id, "author": "ben-stone", "allowed": True, "body-sha": "b5" * 32}
            for comment_id in ("c1", "c2")
        ]
        return PullRequestWatch.model_validate(
            {
                "number": 7,
                "url": "https://host.example/pull/7",
                "ticket": ticket,
                "head": "feature/T9.01",
                "base": "develop",
                "draft": False,
                "automerge": True,
                "checks": "success",
                "review": "changes-requested",
                "merge": "waits-for-checks",
                "comments": comments,
                "read-at": datetime(2026, 12, 1, 9, 5, 7, tzinfo=UTC),
            }
        )

    def open_round(self, watch: PullRequestWatch, comments: List[str]) -> FixRound:
        return asyncio.run(PlanApprovalGate().open_round(watch, comments))

    def contents(self, folder: Path) -> Dict[Path, bytes]:
        return {path: path.read_bytes() for path in folder.rglob("*") if path.is_file()}

    def test_the_gate_is_a_fix_round_gate(self) -> None:
        assert isinstance(PlanApprovalGate(), FixRoundGate)

    def test_a_round_waits_at_the_plan_approval_with_the_given_comments(self) -> None:
        opened = self.open_round(self.a_watch(), ["c2", "c1"])

        assert opened.gate == RoundGate.PLAN_APPROVAL
        assert opened.comments == ["c2", "c1"]
        assert opened.id == "T9.01-r20261201090507"
        assert re.fullmatch(FixRound.ID_PATTERN, opened.id)

    @pytest.mark.parametrize(("ticket", "comments"), [(None, ["c1"]), ("T9.01", [])])
    def test_a_round_without_a_ticket_or_a_comment_is_held(self, ticket: Optional[str], comments: List[str]) -> None:
        with pytest.raises(SEWatchRoundHeld):
            self.open_round(self.a_watch(ticket), comments)

    def test_opening_a_round_writes_no_file(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = SampleRepository().create(tmp_path)
        monkeypatch.chdir(root)
        before = self.contents(tmp_path)

        self.open_round(self.a_watch(), ["c1"])

        assert self.contents(tmp_path) == before
