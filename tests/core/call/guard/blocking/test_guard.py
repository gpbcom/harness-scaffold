from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Callable, List, Optional, Sequence

import pytest

from hscaffold.core.call.exception import SECallPolicyInvalid
from hscaffold.core.call.guard.blocking.guard import SyncCallGuard
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.file.lock.exception import SELockError, SELockTimeoutError
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.core.call.policy.policy import RetryPolicy


class TestSyncCallGuard:
    def _policy(
        self,
        attempts: int = 3,
        wait_s: float = 0.01,
        max_wait_s: float = 1.0,
        retried: Sequence[str] = ("SELockTimeoutError",),
    ) -> RetryPolicy:
        return RetryPolicy.model_validate(
            {
                "attempts": attempts,
                "wait-s": wait_s,
                "factor": 2.0,
                "wait-s-max": max_wait_s,
                "retried": list(retried),
            }
        )

    def _failing(self, errors: List[BaseException], calls: List[str]) -> Callable[[str], str]:
        def fetch(name: str) -> str:
            calls.append(name)
            if len(calls) <= len(errors):
                raise errors[len(calls) - 1]
            return f"fetched {name}"

        return fetch

    def _messages(self, caplog: pytest.LogCaptureFixture, level: int) -> List[str]:
        return [record.getMessage() for record in caplog.records if record.levelno == level]

    def _policy_file(self, path: Path, attempts: int) -> None:
        entry = f"    attempts: {attempts}\n    retried: [SELockTimeoutError]\n"
        path.write_text(f"call-retry:\n  agent.default:\n{entry}  http.default:\n{entry}", encoding="utf-8")

    @pytest.mark.parametrize(
        ("cause", "action", "expected_cause", "expected_action"),
        [
            (None, None, "The file is gone.", "Restore the file."),
            ("Git cannot read.", None, "Git cannot read.", "Restore the file."),
            (None, "Run it again.", "The file is gone.", "Run it again."),
            ("Git cannot read.", "Run it again.", "Git cannot read.", "Run it again."),
        ],
    )
    def test_a_mapped_error_raised_for_good_gives_the_target_family_error_from_it(
        self, cause: Optional[str], action: Optional[str], expected_cause: str, expected_action: str
    ) -> None:
        caught = SETextFileUnreadable("The file is gone.", "Restore the file.")
        calls: List[str] = []
        guarded = SyncCallGuard(SEGitError, cause=cause, action=action)(self._failing([caught], calls))
        with pytest.raises(SEGitError) as raised:
            guarded("main")
        assert raised.value.__cause__ is caught
        assert (raised.value.cause, raised.value.action) == (expected_cause, expected_action)
        assert calls == ["main"]

    def test_a_mapped_error_is_logged_at_error_with_the_call_and_its_type(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        caught = SETextFileUnreadable("The file is gone.", "Restore the file.")
        fetch = self._failing([caught], [])
        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitError):
            SyncCallGuard(SEGitError)(fetch)("main")
        assert self._messages(caplog, logging.ERROR) == [f"{fetch.__qualname__} failed for good: SETextFileUnreadable."]

    @pytest.mark.parametrize(
        "error",
        [
            SEGitError("Git is missing.", "Install Git."),
            ValueError("not a number"),
            KeyboardInterrupt(),
        ],
        ids=["target-family", "unmapped", "keyboard-interrupt"],
    )
    def test_an_error_the_guard_does_not_map_comes_out_unchanged(self, error: BaseException) -> None:
        calls: List[str] = []
        guarded = SyncCallGuard(SEGitError, policy=self._policy())(self._failing([error] * 3, calls))
        with pytest.raises(type(error)) as raised:
            guarded("main")
        assert raised.value is error
        assert calls == ["main"]

    def test_an_error_outside_the_mapped_types_comes_out_unchanged(self) -> None:
        error = SETextFileUnreadable("The file is gone.", "Restore the file.")
        guarded = SyncCallGuard(SEGitError, mapped=(SELockError,))(self._failing([error], []))
        with pytest.raises(SETextFileUnreadable) as raised:
            guarded("main")
        assert raised.value is error

    def test_a_keyboard_interrupt_is_not_retried_even_when_its_name_is_retried(self) -> None:
        error = KeyboardInterrupt()
        calls: List[str] = []
        policy = RetryPolicy.model_construct(
            attempts=3, wait_s=0.01, factor=2.0, max_wait_s=1.0, retried=["KeyboardInterrupt"]
        )
        guarded = SyncCallGuard(SEGitError, policy=policy)(self._failing([error] * 3, calls))
        with pytest.raises(KeyboardInterrupt) as raised:
            guarded("main")
        assert raised.value is error
        assert calls == ["main"]

    def test_a_retried_error_is_retried_until_the_call_succeeds(self) -> None:
        error = SELockTimeoutError("The lock is held.", "Wait.")
        calls: List[str] = []
        guarded = SyncCallGuard(SEGitError, policy=self._policy(attempts=3))(self._failing([error] * 2, calls))
        assert guarded("main") == "fetched main"
        assert calls == ["main"] * 3

    def test_no_call_is_made_beyond_the_attempts(self) -> None:
        error = SELockTimeoutError("The lock is held.", "Wait.")
        calls: List[str] = []
        guarded = SyncCallGuard(SEGitError, policy=self._policy(attempts=2))(self._failing([error] * 5, calls))
        with pytest.raises(SEGitError) as raised:
            guarded("main")
        assert raised.value.__cause__ is error
        assert calls == ["main"] * 2

    @pytest.mark.parametrize(
        ("max_wait_s", "waits"),
        [(1.0, ("0.010", "0.020")), (0.015, ("0.010", "0.015"))],
        ids=["growing", "capped"],
    )
    def test_each_retry_is_logged_at_warning_with_its_attempt_and_its_wait(
        self, caplog: pytest.LogCaptureFixture, max_wait_s: float, waits: Sequence[str]
    ) -> None:
        error = SELockTimeoutError("The lock is held.", "Wait.")
        fetch = self._failing([error] * 2, [])
        with caplog.at_level(logging.DEBUG):
            SyncCallGuard(SEGitError, policy=self._policy(max_wait_s=max_wait_s))(fetch)("main")
        start = f"Retrying {fetch.__qualname__} after SELockTimeoutError: attempt"
        assert self._messages(caplog, logging.WARNING) == [
            f"{start} 2 of 3 in {waits[0]} s.",
            f"{start} 3 of 3 in {waits[1]} s.",
        ]

    def test_an_error_the_policy_does_not_retry_is_mapped_at_once(self) -> None:
        error = SETextFileUnreadable("The file is gone.", "Restore the file.")
        calls: List[str] = []
        guarded = SyncCallGuard(SEGitError, policy=self._policy())(self._failing([error] * 3, calls))
        with pytest.raises(SEGitError):
            guarded("main")
        assert calls == ["main"]

    @pytest.mark.parametrize(
        ("asked_s", "max_wait_s", "logged"),
        [(0.02, 1.0, "0.020"), (0.02, 0.015, "0.015"), (True, 1.0, "0.010")],
        ids=["asked", "asked-and-capped", "a-boolean-is-no-wait"],
    )
    def test_the_wait_the_error_asks_for_is_the_one_made(
        self, caplog: pytest.LogCaptureFixture, asked_s: float, max_wait_s: float, logged: str
    ) -> None:
        error = SELockTimeoutError("The lock is held.", "Wait.")
        error.wait_s = asked_s  # type: ignore[attr-defined]
        guard = SyncCallGuard(SEGitError, policy=self._policy(attempts=2, max_wait_s=max_wait_s))
        with caplog.at_level(logging.DEBUG):
            guard(self._failing([error], []))("main")
        [warning] = self._messages(caplog, logging.WARNING)
        assert warning.endswith(f"attempt 2 of 2 in {logged} s.")

    def test_a_retry_really_waits(self) -> None:
        error = SELockTimeoutError("The lock is held.", "Wait.")
        guarded = SyncCallGuard(SEGitError, policy=self._policy(attempts=2, wait_s=0.05))(self._failing([error], []))
        started_s = time.monotonic()
        guarded("main")
        assert time.monotonic() - started_s >= 0.05

    def test_the_policy_of_a_key_is_read_at_each_call(self, tmp_path: Path) -> None:
        path = tmp_path / "app.yaml"
        self._policy_file(path, attempts=2)
        error = SELockTimeoutError("The lock is held.", "Wait.")
        calls: List[str] = []
        guard = SyncCallGuard(SEGitError, policy="http.default", policies=RetryPolicyFile(path))
        guarded = guard(self._failing([error] * 20, calls))
        with pytest.raises(SEGitError):
            guarded("first")
        self._policy_file(path, attempts=10)
        with pytest.raises(SEGitError):
            guarded("second")
        assert calls == ["first"] * 2 + ["second"] * 10

    def test_a_key_that_names_no_policy_is_refused_before_the_call(self, tmp_path: Path) -> None:
        path = tmp_path / "app.yaml"
        self._policy_file(path, attempts=2)
        calls: List[str] = []
        guard = SyncCallGuard(SEGitError, policy="nonsense", policies=RetryPolicyFile(path))
        with pytest.raises(SECallPolicyInvalid):
            guard(self._failing([], calls))("main")
        assert calls == []

    def test_no_policy_makes_one_attempt_only(self) -> None:
        error = SELockTimeoutError("The lock is held.", "Wait.")
        calls: List[str] = []
        with pytest.raises(SEGitError):
            SyncCallGuard(SEGitError)(self._failing([error] * 3, calls))("main")
        assert calls == ["main"]

    def test_a_decorated_method_keeps_its_names_its_arguments_and_its_result(self) -> None:
        class Repository:
            @SyncCallGuard(SEGitError)
            def fetch(self, name: str, depth: int = 1) -> str:
                """Fetch one branch."""
                return f"{name} at {depth}"

        assert Repository().fetch("main", depth=3) == "main at 3"
        assert Repository.fetch.__name__ == "fetch"
        assert Repository.fetch.__qualname__.endswith("<locals>.Repository.fetch")
        assert Repository.fetch.__doc__ == "Fetch one branch."
        assert hasattr(Repository.fetch, "__wrapped__")

    @pytest.mark.parametrize("failures", [1, 2], ids=["succeeding", "failing"])
    def test_no_log_record_holds_an_argument_a_result_or_an_error_message(
        self, caplog: pytest.LogCaptureFixture, failures: int
    ) -> None:
        error = SELockTimeoutError("secret-cause.", "secret-action.")
        calls: List[str] = []

        def fetch(token: str) -> str:
            calls.append(token)
            if len(calls) <= failures:
                raise error
            return "secret-result"

        guarded = SyncCallGuard(SEGitError, policy=self._policy(attempts=2))(fetch)
        with caplog.at_level(logging.DEBUG):
            if failures < 2:
                assert guarded("secret-argument") == "secret-result"
            else:
                with pytest.raises(SEGitError):
                    guarded("secret-argument")
        assert caplog.records
        assert "secret" not in caplog.text
