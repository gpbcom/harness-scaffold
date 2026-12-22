from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.label.label import ApprovalLabelGuard
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError

LOGGER = "hscaffold.extension.adapter.git.label.label"
LABEL = "approved"


class TestApprovalLabelGuard:
    def _guard(self, git_config: GitConfig, caller: GitCaller, tmp_path: Path) -> ApprovalLabelGuard:
        adapter = PlainGitAdapter(git_config, caller, tmp_path)
        return ApprovalLabelGuard(adapter, LABEL)

    def test_an_agent_removing_the_approval_label_is_refused(self, git_config: GitConfig, tmp_path: Path) -> None:
        guard = self._guard(git_config, GitCaller.AGENT, tmp_path)
        with pytest.raises(SEGitHostReservedError) as raised:
            guard.check_removal(LABEL)
        assert raised.value.operation == "remove_approval_label"
        assert raised.value.operation == ApprovalLabelGuard.OPERATION
        assert raised.value.adapter_id == "plain"

    def test_the_refusal_is_logged_at_error(
        self, git_config: GitConfig, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        guard = self._guard(git_config, GitCaller.AGENT, tmp_path)
        with caplog.at_level(logging.DEBUG, logger=LOGGER), pytest.raises(SEGitHostReservedError):
            guard.check_removal(LABEL)
        errors = [record for record in caplog.records if record.name == LOGGER and record.levelno == logging.ERROR]
        assert len(errors) == 1

    @pytest.mark.parametrize("caller", [member for member in GitCaller if member != GitCaller.AGENT])
    def test_a_person_removing_the_approval_label_passes(
        self, git_config: GitConfig, tmp_path: Path, caller: GitCaller
    ) -> None:
        guard = self._guard(git_config, caller, tmp_path)
        guard.check_removal(LABEL)

    def test_an_agent_removing_another_label_passes(self, git_config: GitConfig, tmp_path: Path) -> None:
        guard = self._guard(git_config, GitCaller.AGENT, tmp_path)
        guard.check_removal("bug")

    @pytest.mark.parametrize("given", [f"  {LABEL}", f"{LABEL}  ", f"  {LABEL}  "])
    def test_a_label_with_spaces_around_it_is_compared_stripped(
        self, git_config: GitConfig, tmp_path: Path, given: str
    ) -> None:
        guard = self._guard(git_config, GitCaller.AGENT, tmp_path)
        with pytest.raises(SEGitHostReservedError):
            guard.check_removal(given)

    def test_the_guarded_label_is_stored_stripped(self, git_config: GitConfig, tmp_path: Path) -> None:
        adapter = PlainGitAdapter(git_config, GitCaller.AGENT, tmp_path)
        guard = ApprovalLabelGuard(adapter, f"  {LABEL}  ")
        with pytest.raises(SEGitHostReservedError):
            guard.check_removal(LABEL)
