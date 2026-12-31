from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentUnavailable
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import FindingSeverity, ReviewDecision, ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.placeholder.placeholder import ReviewPlaceholders
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.exception import SETicketToolMissing
from hscaffold.module.ticket.review.agent.agent import ReviewAgent
from hscaffold.module.ticket.review.exception import SETicketReviewNoVerdict
from tests.core.git.sample_repository import SampleRepository
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.review.agent.stand_in_reviewer import StandInReviewerAdapter
from tests.module.ticket.run.helpers import a_config

APPROVE: Dict[str, JsonValue] = {"verdict": "approve", "findings": []}
MIXED: Dict[str, JsonValue] = {
    "verdict": "changes",
    "findings": [
        {"lens": "safety", "severity": "blocking", "file": "src/a.py", "line": 3, "text": "BLOCK-MARKER"},
        {"severity": "follow-up", "text": "FOLLOW-MARKER"},
    ],
}
INVALID: Dict[str, JsonValue] = {"verdict": "maybe", "findings": []}


class TestReviewAgent:
    DIFF = "DIFF-MARKER"
    ASSUMPTION = "ASSUMPTION-MARKER"

    def _finding(self) -> ReviewFinding:
        return ReviewFinding(severity=FindingSeverity.BLOCKING, file="src/a.py", text="OPEN-MARKER")

    def _root(self, folder: Path) -> Path:
        return SampleRepository().create(folder)

    def _journal(self, root: Path) -> CallJournal:
        return CallJournal(root, home=root.parent / "home")

    def _reviewer(self, folder: Path, root: Path, adapter: Optional[AiToolAdapter]) -> ReviewAgent:
        credit = CreditCheck(CreditPolicy(), folder=folder / "credits")
        throttle = MachineThrottle(None, str(root), credit=credit, folder=folder / "throttle")
        agent = TicketAgent(root, adapter, journal=self._journal(root), throttle=throttle, credit=credit)
        return ReviewAgent(root, agent)

    def _ask(
        self,
        reviewer: ReviewAgent,
        mode: ReviewMode = ReviewMode.FULL,
        config: Optional[HarnessConfig] = None,
    ) -> ReviewAnswer:
        findings = [self._finding()] if mode == ReviewMode.CONFIRM else []
        chosen = config if config else a_config()
        return asyncio.run(reviewer.review(chosen, "T9.01", mode, self.DIFF, [self.ASSUMPTION], findings))

    def _review(
        self,
        folder: Path,
        answers: List[JsonValue],
        mode: ReviewMode = ReviewMode.FULL,
    ) -> Tuple[ReviewAnswer, StandInReviewerAdapter]:
        adapter = StandInReviewerAdapter(folder / "stand-in", answers)
        reviewer = self._reviewer(folder, self._root(folder), adapter)
        return self._ask(reviewer, mode), adapter

    def test_a_full_review_fills_the_full_template(self, tmp_path: Path) -> None:
        _, adapter = self._review(tmp_path, [APPROVE])
        prompt = adapter.requests[0].prompt
        assert prompt.startswith("Agent: reviewer")
        assert "Task: review" in prompt
        assert "T9.01" in prompt
        assert self.DIFF in prompt
        assert f"- {self.ASSUMPTION}" in prompt

    def test_a_confirm_review_fills_the_confirm_template_with_the_open_findings(self, tmp_path: Path) -> None:
        _, adapter = self._review(tmp_path, [APPROVE], ReviewMode.CONFIRM)
        prompt = adapter.requests[0].prompt
        assert "Agent: reviewer" in prompt
        assert "OPEN-MARKER" in prompt
        assert "src/a.py" in prompt

    def test_the_two_modes_use_different_templates(self, tmp_path: Path) -> None:
        _, full = self._review(tmp_path / "full", [APPROVE])
        _, confirm = self._review(tmp_path / "confirm", [APPROVE], ReviewMode.CONFIRM)
        assert full.requests[0].prompt != confirm.requests[0].prompt

    def test_the_prompt_says_that_a_contradicting_assumption_is_blocking(self, tmp_path: Path) -> None:
        _, adapter = self._review(tmp_path, [APPROVE])
        prompt = adapter.requests[0].prompt.lower()
        assert "assumption" in prompt
        assert "contradict" in prompt
        assert "blocking" in prompt

    def test_the_request_runs_the_reviewer_kind_with_read_only_tools(self, tmp_path: Path) -> None:
        _, adapter = self._review(tmp_path, [APPROVE])
        request = adapter.requests[0]
        assert request.tier == AgentTier.STRONG
        assert request.tools == [AgentTool.READ, AgentTool.SEARCH]
        assert request.task_id == "T9.01"

    def test_one_blocking_and_one_follow_up_finding_are_returned(self, tmp_path: Path) -> None:
        answer, _ = self._review(tmp_path, [MIXED])
        assert answer.verdict == ReviewDecision.CHANGES
        assert [finding.text for finding in answer.blocking] == ["BLOCK-MARKER"]
        assert [finding.text for finding in answer.follow_ups] == ["FOLLOW-MARKER"]

    def test_an_assumption_marked_blocking_by_the_reviewer_is_a_blocking_finding(self, tmp_path: Path) -> None:
        contradiction: Dict[str, JsonValue] = {
            "verdict": "changes",
            "findings": [{"severity": "blocking", "text": f"{self.ASSUMPTION} contradicts the specifications."}],
        }
        answer, _ = self._review(tmp_path, [contradiction])
        assert [finding.blocking for finding in answer.findings] == [True]

    def test_a_first_answer_that_is_no_valid_verdict_is_asked_once_more(self, tmp_path: Path) -> None:
        answer, adapter = self._review(tmp_path, [INVALID, MIXED])
        assert len(adapter.requests) == 2
        assert [finding.text for finding in answer.blocking] == ["BLOCK-MARKER"]

    def test_a_first_answer_that_is_not_an_object_is_asked_once_more(self, tmp_path: Path) -> None:
        answer, adapter = self._review(tmp_path, ["plain text", APPROVE])
        assert len(adapter.requests) == 2
        assert answer.verdict == ReviewDecision.APPROVE

    def test_two_refused_answers_raise_after_two_runs_and_log_an_error(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self._root(tmp_path)
        adapter = StandInReviewerAdapter(tmp_path / "stand-in", [INVALID, INVALID, APPROVE])
        with caplog.at_level(logging.ERROR), pytest.raises(SETicketReviewNoVerdict) as raised:
            self._ask(self._reviewer(tmp_path, root, adapter))
        assert len(adapter.requests) == ReviewAgent.ATTEMPTS_MAX
        assert raised.value.cause == "The reviewer of T9.01 gave no valid verdict in 2 attempts."
        assert raised.value.action == "Run the review again."
        assert [record for record in caplog.records if record.levelno == logging.ERROR]

    def test_a_retried_review_is_one_call_of_the_reviewer_kind(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        adapter = StandInReviewerAdapter(tmp_path / "stand-in", [INVALID, APPROVE])
        self._ask(self._reviewer(tmp_path, root, adapter))
        records = self._journal(root).read()
        assert [(record.kind, record.ticket, record.attempts, record.status) for record in records] == [
            (AgentKind.REVIEWER, "T9.01", 2, CallStatus.DONE)
        ]

    def test_the_reviewer_runs_in_a_throwaway_worktree_that_is_gone_afterwards(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        adapter = StandInReviewerAdapter(tmp_path / "stand-in", [APPROVE])
        self._ask(self._reviewer(tmp_path, root, adapter))
        folder, linked = adapter.ran_in()
        assert linked
        assert folder != root
        assert not folder.exists()
        listed = subprocess.run(
            ["git", "worktree", "list", "--porcelain"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout
        assert listed.count("worktree ") == 1

    def test_an_unavailable_tool_passes_through_unchanged(self, tmp_path: Path) -> None:
        adapter = StandInAiToolAdapter(executable=str(tmp_path / "no-such-tool"))
        with pytest.raises(SEAgentUnavailable):
            self._ask(self._reviewer(tmp_path, self._root(tmp_path), adapter))

    def test_no_tool_in_the_configuration_is_refused(self, tmp_path: Path) -> None:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [],
            }
        )
        with pytest.raises(SETicketToolMissing):
            self._ask(self._reviewer(tmp_path, self._root(tmp_path), None), config=config)

    @pytest.mark.parametrize(
        "answers",
        [
            [MIXED],
            [{"verdict": "ANSWER-MARKER", "findings": []}, MIXED],
        ],
    )
    def test_the_logs_never_quote_the_diff_or_the_answer(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, answers: List[JsonValue]
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            self._review(tmp_path, answers)
        assert "1 blocking and 1 follow-up" in caplog.text
        for marker in (self.DIFF, self.ASSUMPTION, "BLOCK-MARKER", "FOLLOW-MARKER", "ANSWER-MARKER"):
            assert marker not in caplog.text

    def test_values_holds_exactly_the_placeholders(self, tmp_path: Path) -> None:
        values = ReviewAgent(tmp_path).values("T9.01", self.DIFF, [self.ASSUMPTION], [self._finding()])
        assert isinstance(values, ReviewPlaceholders)
        assert set(ReviewPlaceholders.model_fields) == {"ticket", "ticket_file", "diff", "assumptions", "findings"}
        assert values.ticket == "T9.01"
        assert values.ticket_file == "docs/tickets/T9.01/TICKET.md"
        assert values.diff == self.DIFF
        assert values.assumptions == f"- {self.ASSUMPTION}"
        assert values.findings.startswith("- ")
        assert "src/a.py" in values.findings
        assert "OPEN-MARKER" in values.findings

    def test_values_writes_none_when_there_is_nothing_to_list(self, tmp_path: Path) -> None:
        values = ReviewAgent(tmp_path).values("T9.01", "", [], [])
        assert values.diff == ""
        assert values.assumptions == "None."
        assert values.findings == "None."

    @pytest.mark.parametrize(
        ("mode", "file", "findings"),
        [
            (ReviewMode.FULL, "full.md", "None."),
            (ReviewMode.CONFIRM, "confirm.md", "- src/a.py: OPEN-MARKER"),
        ],
    )
    def test_the_prompt_is_the_template_filled_with_each_placeholder(
        self, tmp_path: Path, mode: ReviewMode, file: str, findings: str
    ) -> None:
        _, adapter = self._review(tmp_path, [APPROVE], mode)
        expected = (AppConfigFile().templates(*ReviewAgent.TEMPLATE_OWNER) / file).read_text(encoding="utf-8")
        for name, value in (
            ("ticket", "T9.01"),
            ("ticket-file", "docs/tickets/T9.01/TICKET.md"),
            ("diff", self.DIFF),
            ("assumptions", f"- {self.ASSUMPTION}"),
            ("findings", findings),
        ):
            expected = expected.replace("{{" + name + "}}", value)
        timeout_s = AgentRunRequestBuilder().timeout_for(AgentKind.REVIEWER)
        time_limit = AgentRunRequestBuilder.TIME_LIMIT_LINE.format(timeout_s=timeout_s)
        assert adapter.requests[0].prompt.strip() == f"{expected.strip()}\n\n{time_limit}"

    def test_the_template_files_are_the_two_review_templates(self) -> None:
        assert (ReviewAgent.TEMPLATE_OWNER, ReviewAgent.FULL_FILE, ReviewAgent.CONFIRM_FILE) == (
            ("ticket", "review"),
            "full.md",
            "confirm.md",
        )
        assert AgentKind.REVIEWER.value == "reviewer"
