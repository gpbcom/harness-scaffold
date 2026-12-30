from __future__ import annotations

import asyncio
import logging
import time
from itertools import pairwise
from typing import Callable, Coroutine, List, Type

import pytest

from hscaffold.core.http.exception import SEHttpError, SEHttpUnreachable
from hscaffold.extension.adapter.http.guard import AdapterCallGuard
from hscaffold.model.core.call.policy.policy import RetryPolicy
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolUnreachableError,
)


class TestAdapterCallGuard:
    def _failing(self, errors: List[BaseException], calls: List[float]) -> Callable[[], Coroutine[None, None, str]]:
        remaining = list(errors)

        async def stand_in() -> str:
            calls.append(time.perf_counter())
            if remaining:
                raise remaining.pop(0)
            return "done"

        return stand_in

    def _unreachable_error(self, error: SEHttpError) -> SEProjectToolUnreachableError:
        return SEProjectToolUnreachableError("sample", "read", "Cannot reach Sample for read.", "Check the network.")

    def _rate_limited(self, wait_s: float) -> SEProjectToolRateLimitedError:
        error = SEProjectToolRateLimitedError("sample", "read", "Sample rate-limits the calls.", "Try again later.")
        error.wait_s = wait_s
        return error

    def _guard(self, attempts: int = 3) -> AdapterCallGuard:
        policy = RetryPolicy(
            attempts=attempts, wait_s=0.0, factor=1.0, max_wait_s=1.0, retried=["SEProjectToolRateLimitedError"]
        )
        return AdapterCallGuard(self._unreachable_error, policy=policy)

    def test_the_guard_maps_the_http_errors_to_what_its_failure_builds(self) -> None:
        guard = AdapterCallGuard(self._unreachable_error)
        assert guard.failure == self._unreachable_error
        assert (guard.target, guard.mapped, guard.policy) == (SEHttpError, (SEHttpError,), None)

    def test_a_call_that_succeeds_gives_its_result_after_one_attempt(self) -> None:
        calls: List[float] = []
        assert asyncio.run(self._guard()(self._failing([], calls))()) == "done"
        assert len(calls) == 1

    @pytest.mark.parametrize("family", [SEHttpUnreachable, SEHttpError], ids=["unreachable", "family-base"])
    def test_an_http_error_is_turned_into_the_error_of_the_failure_and_raised_from_it(
        self, family: Type[SEHttpError]
    ) -> None:
        error = family("No answer.", "Check the network.")
        calls: List[float] = []
        with pytest.raises(SEProjectToolUnreachableError) as caught:
            asyncio.run(self._guard()(self._failing([error], calls))())
        assert caught.value.__cause__ is error
        assert (caught.value.adapter_id, caught.value.operation) == ("sample", "read")
        assert len(calls) == 1

    def test_an_unreachable_error_is_logged_at_error_with_the_coroutine_and_without_its_message(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        error = SEHttpUnreachable("No answer from secret-token-123.", "Check secret-token-123.")
        stand_in = self._failing([error], [])
        with caplog.at_level(logging.DEBUG), pytest.raises(SEProjectToolUnreachableError):
            asyncio.run(self._guard()(stand_in)())
        errors = [record.getMessage() for record in caplog.records if record.levelno == logging.ERROR]
        assert any(stand_in.__qualname__ in message and "SEHttpUnreachable" in message for message in errors)
        assert "secret-token-123" not in caplog.text

    def test_a_rate_limit_is_retried_until_the_call_succeeds_after_the_waits_it_asks_for(self) -> None:
        calls: List[float] = []
        errors: List[BaseException] = [self._rate_limited(0.05), self._rate_limited(0.05)]
        assert asyncio.run(self._guard()(self._failing(errors, calls))()) == "done"
        assert len(calls) == 3
        assert all(later - earlier >= 0.045 for earlier, later in pairwise(calls))

    def test_a_rate_limit_that_outlasts_every_attempt_is_raised_unchanged(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        calls: List[float] = []
        errors: List[BaseException] = [self._rate_limited(0.0) for _ in range(3)]
        stand_in = self._failing(errors, calls)
        with caplog.at_level(logging.DEBUG), pytest.raises(SEProjectToolRateLimitedError) as caught:
            asyncio.run(self._guard()(stand_in)())
        assert caught.value is errors[2]
        assert caught.value.__cause__ is None
        assert len(calls) == 3
        assert any(
            record.levelno == logging.ERROR and stand_in.__qualname__ in record.getMessage()
            for record in caplog.records
        )

    @pytest.mark.parametrize(
        "error",
        [ValueError("bad value"), asyncio.CancelledError(), KeyboardInterrupt()],
        ids=["value-error", "cancelled-error", "keyboard-interrupt"],
    )
    def test_an_error_that_is_not_an_http_error_passes_unchanged_on_the_first_attempt(
        self, error: BaseException
    ) -> None:
        calls: List[float] = []
        decorated = self._guard()(self._failing([error], calls))

        async def scenario() -> None:
            with pytest.raises(type(error)) as caught:
                await decorated()
            assert caught.value is error

        asyncio.run(scenario())
        assert len(calls) == 1

    def test_other_coroutines_run_while_the_guard_waits(self) -> None:
        calls: List[float] = []
        ticks: List[float] = []
        decorated = self._guard(attempts=2)(self._failing([self._rate_limited(0.1)], calls))

        async def ticker() -> None:
            for _ in range(3):
                await asyncio.sleep(0.01)
                ticks.append(time.perf_counter())

        async def scenario() -> None:
            await asyncio.gather(decorated(), ticker())

        asyncio.run(scenario())
        assert len(calls) == 2
        assert [calls[0] < tick < calls[1] for tick in ticks] == [True, True, True]
