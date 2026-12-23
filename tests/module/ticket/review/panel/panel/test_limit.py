from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.review.panel.panel import ReviewPanel
from tests.module.ticket.review.panel.panel.helpers import THREE_LENSES, a_limited_config, an_answer, give_verdict
from tests.module.ticket.review.panel.panel.stand_in_lens_reviewer import StandInLensReviewer


class TestReviewPanelLimit:
    @pytest.mark.parametrize(("max_agents", "limit"), [(None, 8), (2, 2), (12, 12)])
    def test_the_limit_is_the_most_agents_of_the_orchestrator_and_8_without_the_section(
        self, tmp_path: Path, max_agents: Optional[int], limit: int
    ) -> None:
        panel = ReviewPanel(StandInLensReviewer(tmp_path, {}))
        assert panel.limit(a_limited_config(max_agents)) == limit

    @pytest.mark.parametrize(("max_agents", "peak"), [(None, 3), (2, 2), (1, 1)])
    def test_the_lenses_run_at_once_and_never_more_than_the_limit(
        self, tmp_path: Path, max_agents: Optional[int], peak: int
    ) -> None:
        reviewer = StandInLensReviewer(tmp_path, {lens: an_answer() for lens in THREE_LENSES})
        give_verdict(reviewer, max_agents=max_agents)
        assert reviewer.peak == peak
        assert len(reviewer.calls) == len(THREE_LENSES)
