from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.pack import enums
from hscaffold.model.module.ticket.review.enums import FindingSeverity
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.agent.agent import TicketAgent
from hscaffold.module.ticket.review.agent.agent import ReviewAgent


class TestReviewAgentLens:
    OTHER_LENSES = ["tests", "security", "performance", "readability"]

    def test_a_reviewer_carries_the_specifications_lens_by_default(self, tmp_path: Path) -> None:
        assert ReviewAgent(tmp_path).lens is enums.ReviewLens.SPECIFICATIONS

    @pytest.mark.parametrize("value", OTHER_LENSES)
    def test_a_lens_given_to_the_constructor_is_kept(self, tmp_path: Path, value: str) -> None:
        lens = enums.ReviewLens(value)
        assert ReviewAgent(tmp_path, TicketAgent(tmp_path), lens).lens is lens

    def test_the_reviewer_of_its_own_lens_is_the_reviewer_itself(self, tmp_path: Path) -> None:
        reviewer = ReviewAgent(tmp_path, TicketAgent(tmp_path), enums.ReviewLens.SECURITY)
        assert reviewer.for_lens(enums.ReviewLens.SECURITY) is reviewer

    @pytest.mark.parametrize("value", OTHER_LENSES)
    def test_the_reviewer_of_another_lens_shares_the_root_and_the_agent_call(self, tmp_path: Path, value: str) -> None:
        lens = enums.ReviewLens(value)
        agent = TicketAgent(tmp_path)
        reviewer = ReviewAgent(tmp_path, agent)
        other = reviewer.for_lens(lens)
        assert isinstance(other, ReviewAgent)
        assert other is not reviewer
        assert other.lens is lens
        assert other.root == reviewer.root
        assert other.agent is agent

    def test_asking_for_another_lens_leaves_the_reviewer_unchanged(self, tmp_path: Path) -> None:
        reviewer = ReviewAgent(tmp_path, TicketAgent(tmp_path))
        reviewer.for_lens(enums.ReviewLens.PERFORMANCE)
        assert reviewer.lens is enums.ReviewLens.SPECIFICATIONS

    def test_a_reviewer_of_another_lens_fills_the_same_placeholders(self, tmp_path: Path) -> None:
        reviewer = ReviewAgent(tmp_path, TicketAgent(tmp_path)).for_lens(enums.ReviewLens.READABILITY)
        finding = ReviewFinding(severity=FindingSeverity.BLOCKING, file="src/a.py", text="OPEN-MARKER")
        values = reviewer.values("T9.01", "DIFF-MARKER", ["ASSUMPTION-MARKER"], [finding])
        assert set(values.model_dump()) == {"ticket", "ticket_file", "diff", "assumptions", "findings"}
