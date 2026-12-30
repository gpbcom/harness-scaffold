from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.call.exception import SECallPolicyInvalid
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing
from hscaffold.model.core.call.catalog.exception import (
    SERetryPolicyCatalogInvalidEntry,
    SERetryPolicyCatalogInvalidKey,
)


class TestRetryPolicyFile:
    DEFAULTS: str = "call-retry:\n  agent.default:\n    attempts: 2\n  http.default:\n    attempts: 4\n"

    def _app_file(self, folder: Path, text: str) -> Path:
        path = folder / "app.yaml"
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_shipped_http_default_sends_again_three_times_a_second_apart(self) -> None:
        policy = RetryPolicyFile().policy("http.default")

        assert (policy.attempts, policy.wait_s, policy.factor, policy.max_wait_s) == (4, 1.0, 1.0, 60.0)

    @pytest.mark.parametrize(
        ("key", "retried"),
        [
            ("http.default", ["SEGitHostRateLimitedError", "SEProjectToolRateLimitedError"]),
            (
                "agent.default",
                ["SEAdapterOutputUnreadable", "SEAgentAnswerInvalid", "SEAgentNotDone", "SEAgentOutputUnreadable"],
            ),
        ],
    )
    def test_each_shipped_default_retries_exactly_its_errors(self, key: str, retried: List[str]) -> None:
        assert sorted(RetryPolicyFile().policy(key).retried) == retried

    def test_the_shipped_agent_default_calls_twice_at_most(self) -> None:
        assert RetryPolicyFile().policy("agent.default").attempts == 2

    @pytest.mark.parametrize("name", ["SEAgentTimeout", "SEAgentUnavailable", "SEAdapterHeadlessUnavailable"])
    def test_the_shipped_agent_default_never_retries_an_agent_that_cannot_answer(self, name: str) -> None:
        assert name not in RetryPolicyFile().policy("agent.default").retried

    @pytest.mark.parametrize(
        ("key", "default"), [("agent.reviewer", "agent.default"), ("http.unlisted", "http.default")]
    )
    def test_a_key_without_an_entry_takes_the_default_of_its_family(self, key: str, default: str) -> None:
        reader = RetryPolicyFile()

        assert reader.policy(key) == reader.policy(default)

    def test_an_invalid_entry_is_refused_by_its_name(self, tmp_path: Path) -> None:
        path = self._app_file(tmp_path, self.DEFAULTS + "  http.bad:\n    attempts: 0\n")

        with pytest.raises(SECallPolicyInvalid) as raised:
            RetryPolicyFile(path).policy("http.bad")

        assert "call-retry.http.bad" in raised.value.cause
        assert isinstance(raised.value.__cause__, SERetryPolicyCatalogInvalidEntry)

    def test_a_missing_section_is_refused(self, tmp_path: Path) -> None:
        path = self._app_file(tmp_path, "comment-styles:\n  .txt: hash\n")

        with pytest.raises(SECallPolicyInvalid) as raised:
            RetryPolicyFile(path).policy("http.default")

        assert "call-retry" in raised.value.cause
        assert isinstance(raised.value.__cause__, SEAppConfigSectionMissing)

    def test_a_key_of_no_family_in_the_file_is_refused(self, tmp_path: Path) -> None:
        path = self._app_file(tmp_path, self.DEFAULTS + "  disk.default:\n    attempts: 2\n")

        with pytest.raises(SECallPolicyInvalid) as raised:
            RetryPolicyFile(path).read()

        assert "call-retry.disk.default" in raised.value.cause
        assert isinstance(raised.value.__cause__, SERetryPolicyCatalogInvalidKey)

    def test_asking_for_a_key_of_no_family_is_refused(self, tmp_path: Path) -> None:
        path = self._app_file(tmp_path, self.DEFAULTS)

        with pytest.raises(SECallPolicyInvalid) as raised:
            RetryPolicyFile(path).policy("disk.default")

        assert isinstance(raised.value.__cause__, SERetryPolicyCatalogInvalidKey)

    def test_a_change_of_the_file_is_seen_by_the_next_call(self, tmp_path: Path) -> None:
        path = self._app_file(tmp_path, self.DEFAULTS + "  http.x:\n    attempts: 3\n")
        reader = RetryPolicyFile(path)
        before = reader.policy("http.x").attempts

        self._app_file(tmp_path, self.DEFAULTS + "  http.x:\n    attempts: 10\n")

        assert (before, reader.policy("http.x").attempts) == (3, 10)
