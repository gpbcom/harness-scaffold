from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from tests.module.board.issue.filing.stand_in_host import HostStandIn


@pytest.fixture
def make_host(tmp_path: Path) -> Callable[..., HostStandIn]:
    def build(
        caller: GitCaller = GitCaller.AGENT,
        label_degradation: bool = False,
        issue_degradation: bool = False,
        issue_error: Optional[SEGitHostError] = None,
    ) -> HostStandIn:
        return HostStandIn(tmp_path, caller, label_degradation, issue_degradation, issue_error)

    return build
