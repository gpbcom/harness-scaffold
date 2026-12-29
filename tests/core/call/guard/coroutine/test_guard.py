from __future__ import annotations

import asyncio
import inspect
import logging
from pathlib import Path
from typing import Callable, Coroutine, List, Optional

import pytest

from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.file.lock.exception import SELockTimeoutError
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.core.call.policy.policy import RetryPolicy


class TestAsyncCallGuard:
    def _failing(self, errors: List[BaseException], calls: List[str]) -> Callable[[], Coroutine[None, None, str]]:
        remaining = list(errors)

        async def stand_in() -> str:
            calls.append("call")
            if remaining:
                raise remaining.pop(0)
            return "done"

        return stand_in

    def _retrying(
        self, attempts: int = 3, wait_s: float = 0.001, factor: float = 1.0, max_wait_s: float = 0.001
    ) -> RetryPolicy:
        return RetryPolicy.model_validate(
            {
                "attempts": attempts,
                "wait_s": wait_s,
                "factor": factor,
                "max_wait_s": max_wait_s,
                "retried": ["SELockTimeoutError"],
            }
        )

    def _locked(self, asked_s: Optional[float] = None) -> SELockTimeoutError:
        error = SELockTimeoutError("The lock is held.", "Try again.")
        if asked_s is not None:
            error.wait_s = asked_s  # type: ignore[attr-defined]
        return error

    def _messages(self, caplog: pytest.LogCaptureFixture, level: int) -> List[str]:
        return [record.getMessage() for record in caplog.records if record.levelno == level]

    def _policy_file(self, path: Path, attempts: int, comment: str) -> None:
        entry = f"    attempts: {attempts}\n    retried: [SELockTimeoutError]\n"
        keys = ("agent.default", "http.default")
        entries = "".join(f"  {key}:\n{entry}" for key in keys)
        path.write_text(f"# {comment}\ncall-retry:\n{entries}", encoding="utf-8")

    def test_a_mapped_error_is_raised_from_the_caught_one_with_the_guard_cause_and_action(self) -> None:
        error = SETextFileUnreadable("cause.", "action.")
        guard = AsyncCallGuard(SEGitError, cause="Cannot fetch.", action="Check the remote.")
        with pytest.raises(SEGitError) as caught:
            asyncio.run(guard(self._failing([error], []))())
        assert caught.value.__cause__ is error
        assert (caught.value.cause, caught.value.action) == ("Cannot fetch.", "Check the remote.")

    def test_a_guard_without_cause_and_action_keeps_those_of_the_caught_error(self) -> None:
        error = SETextFileUnreadable("cause.", "action.")
        with pytest.raises(SEGitError) as caught:
            asyncio.run(AsyncCallGuard(SEGitError)(self._failing([error], []))())
        assert caught.value.__cause__ is error
        assert (caught.value.cause, caught.value.action) == ("cause.", "action.")

    def test_a_mapped_error_is_logged_at_error_with_the_function_and_the_error_type(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        stand_in = self._failing([SETextFileUnreadable("cause.", "action.")], [])
        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitError):
            asyncio.run(AsyncCallGuard(SEGitError)(stand_in)())
        assert self._messages(caplog, logging.ERROR) == [
            f"{stand_in.__qualname__} failed for good: SETextFileUnreadable."
        ]

    @pytest.mark.parametrize(
        "error",
        [SEGitError("cause.", "action."), ValueError("bad value"), asyncio.CancelledError()],
        ids=["target-family", "value-error", "cancelled-error"],
    )
    def test_an_error_that_is_not_mapped_comes_out_unchanged_after_one_call(self, error: BaseException) -> None:
        calls: List[str] = []
        policy = RetryPolicy(attempts=3, retried=["SELockTimeoutError"])
        decorated = AsyncCallGuard(SEGitError, policy=policy)(self._failing([error], calls))

        async def scenario() -> None:
            with pytest.raises(type(error)) as caught:
                await decorated()
            assert caught.value is error

        asyncio.run(scenario())
        assert calls == ["call"]

    def test_a_retried_error_of_the_target_family_comes_out_unchanged_after_its_last_attempt(self) -> None:
        calls: List[str] = []
        errors: List[BaseException] = [SEGitError("first.", "action."), SEGitError("second.", "action.")]
        policy = RetryPolicy(attempts=2, retried=["SEGitError"])
        with pytest.raises(SEGitError) as caught:
            asyncio.run(AsyncCallGuard(SEGitError, policy=policy)(self._failing(errors, calls))())
        assert caught.value is errors[1]
        assert calls == ["call", "call"]

    def test_a_call_succeeds_on_the_last_allowed_attempt(self) -> None:
        calls: List[str] = []
        stand_in = self._failing([self._locked(), self._locked()], calls)
        decorated = AsyncCallGuard(SEGitError, policy=self._retrying())(stand_in)
        assert asyncio.run(decorated()) == "done"
        assert len(calls) == 3

    def test_no_attempt_is_made_beyond_the_allowed_ones(self) -> None:
        calls: List[str] = []
        errors: List[BaseException] = [self._locked() for _ in range(5)]
        decorated = AsyncCallGuard(SEGitError, policy=self._retrying())(self._failing(errors, calls))
        with pytest.raises(SEGitError) as caught:
            asyncio.run(decorated())
        assert caught.value.__cause__ is errors[2]
        assert len(calls) == 3

    @pytest.mark.parametrize(
        ("asked_s", "wait_s", "factor", "max_wait_s", "waits"),
        [
            (None, 0.001, 2.0, 0.01, ["0.001", "0.002"]),
            (None, 0.002, 3.0, 0.003, ["0.002", "0.003"]),
            (0.004, 0.001, 1.0, 0.01, ["0.004", "0.004"]),
            (5.0, 0.001, 1.0, 0.002, ["0.002", "0.002"]),
        ],
        ids=["growing", "capped", "asked", "asked-above-the-cap"],
    )
    def test_each_retry_is_logged_at_warning_with_its_attempt_and_wait(
        self,
        caplog: pytest.LogCaptureFixture,
        asked_s: Optional[float],
        wait_s: float,
        factor: float,
        max_wait_s: float,
        waits: List[str],
    ) -> None:
        stand_in = self._failing([self._locked(asked_s), self._locked(asked_s)], [])
        policy = self._retrying(wait_s=wait_s, factor=factor, max_wait_s=max_wait_s)
        with caplog.at_level(logging.DEBUG):
            asyncio.run(AsyncCallGuard(SEGitError, policy=policy)(stand_in)())
        prefix = f"Retrying {stand_in.__qualname__} after SELockTimeoutError: attempt"
        assert self._messages(caplog, logging.WARNING) == [
            f"{prefix} 2 of 3 in {waits[0]} s.",
            f"{prefix} 3 of 3 in {waits[1]} s.",
        ]

    def test_an_error_that_is_not_retried_is_mapped_after_one_call(self) -> None:
        calls: List[str] = []
        stand_in = self._failing([self._locked()], calls)
        with pytest.raises(SEGitError):
            asyncio.run(AsyncCallGuard(SEGitError, policy=RetryPolicy(attempts=3))(stand_in)())
        assert calls == ["call"]

    def test_other_coroutines_run_while_the_guard_waits(self) -> None:
        steps: List[str] = []
        policy = self._retrying(attempts=2, wait_s=0.05, max_wait_s=0.05)
        decorated = AsyncCallGuard(SEGitError, policy=policy)(self._failing([self._locked()], steps))

        async def other() -> None:
            await asyncio.sleep(0)
            steps.append("other")

        async def scenario() -> None:
            await asyncio.gather(decorated(), other())

        asyncio.run(scenario())
        assert steps == ["call", "other", "call"]

    def test_a_cancellation_during_the_wait_stops_the_call_without_a_retry(self) -> None:
        calls: List[str] = []
        policy = self._retrying(attempts=2, wait_s=30.0, max_wait_s=30.0)
        decorated = AsyncCallGuard(SEGitError, policy=policy)(self._failing([self._locked()], calls))

        async def scenario() -> None:
            task = asyncio.create_task(decorated())
            while not calls and not task.done():
                await asyncio.sleep(0)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await asyncio.wait_for(task, timeout=5.0)

        asyncio.run(scenario())
        assert calls == ["call"]

    def test_the_policy_of_a_key_is_read_at_each_call(self, tmp_path: Path) -> None:
        path = tmp_path / "app.yaml"
        calls: List[str] = []
        errors: List[BaseException] = [self._locked() for _ in range(4)]
        guard = AsyncCallGuard(SEGitError, policy="http.default", policies=RetryPolicyFile(path))
        self._policy_file(path, 1, "first")
        decorated = guard(self._failing(errors, calls))
        with pytest.raises(SEGitError):
            asyncio.run(decorated())
        assert len(calls) == 1
        self._policy_file(path, 3, "second, of another size")
        with pytest.raises(SEGitError):
            asyncio.run(decorated())
        assert len(calls) == 4

    def test_without_a_policy_the_call_is_attempted_once(self) -> None:
        calls: List[str] = []
        with pytest.raises(SEGitError):
            asyncio.run(AsyncCallGuard(SEGitError)(self._failing([self._locked()], calls))())
        assert calls == ["call"]

    def test_a_decorated_method_keeps_its_identity_arguments_and_result(self) -> None:
        class Fetcher:
            @AsyncCallGuard(SEGitError)
            async def fetch(self, name: str, depth: int = 1) -> str:
                """Fetch one name."""
                return f"{name}:{depth}"

        assert Fetcher.fetch.__name__ == "fetch"
        assert Fetcher.fetch.__qualname__.endswith("<locals>.Fetcher.fetch")
        assert Fetcher.fetch.__doc__ == "Fetch one name."
        assert inspect.iscoroutinefunction(Fetcher.fetch)
        assert inspect.unwrap(Fetcher.fetch) is not Fetcher.fetch
        coroutine = Fetcher().fetch("main", depth=2)
        assert inspect.iscoroutine(coroutine)
        assert asyncio.run(coroutine) == "main:2"

    @pytest.mark.parametrize("failures", [1, 2], ids=["recovered", "failed-for-good"])
    def test_no_log_holds_the_arguments_the_result_or_the_error_message(
        self, caplog: pytest.LogCaptureFixture, failures: int
    ) -> None:
        remaining = failures

        async def stand_in(argument: str) -> str:
            nonlocal remaining
            if remaining:
                remaining -= 1
                raise SELockTimeoutError("secret-cause.", "secret-action.")
            return "secret-result"

        decorated = AsyncCallGuard(SEGitError, policy=self._retrying(attempts=2))(stand_in)
        with caplog.at_level(logging.DEBUG):
            if failures == 1:
                assert asyncio.run(decorated("secret-argument")) == "secret-result"
            else:
                with pytest.raises(SEGitError):
                    asyncio.run(decorated("secret-argument"))
        assert self._messages(caplog, logging.WARNING)
        assert "secret" not in caplog.text
