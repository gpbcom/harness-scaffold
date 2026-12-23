from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.hooks.touched.worker_changes import WorkerChanges


class TestWorkerCommitSubjects:
    @pytest.mark.parametrize("subject", ["T7.05 K01: x", "T7.05 K99: x", "T7.05 K100: x", "T7.05 K115: tests"])
    def test_a_task_commit_names_its_ticket(self, subject: str) -> None:
        found = WorkerChanges.COMMIT_PATTERN.match(subject)
        assert found is not None
        assert found.group(1) == "T7.05"

    @pytest.mark.parametrize("subject", ["T7.05 K1: x", "T7.05 K: x", "T7.05 k01: x", "T7.05 T01: x", "K100: x"])
    def test_a_subject_that_names_no_task_is_not_a_task_commit(self, subject: str) -> None:
        assert WorkerChanges.COMMIT_PATTERN.match(subject) is None
