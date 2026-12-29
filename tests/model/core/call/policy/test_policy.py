from __future__ import annotations

# Standard library imports
from asyncio import CancelledError
from typing import List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.lock.exception import SELockError, SELockTimeoutError, SELockUnavailableError
from hscaffold.model.core.call.policy.exception import (
    SEInvalidRetryPolicyException,
    SERetryPolicyInvalidAttempts,
    SERetryPolicyInvalidFactor,
    SERetryPolicyInvalidRetried,
    SERetryPolicyInvalidWaitS,
    SERetryPolicyInvalidWaitSMax,
    SERetryPolicyWaitAboveMax,
)
from hscaffold.model.core.call.policy.policy import RetryPolicy


class TestRetryPolicy:
    def test_defaults(self) -> None:
        policy = RetryPolicy()
        assert policy.attempts == 1
        assert policy.wait_s == 0.0
        assert policy.factor == 1.0
        assert policy.max_wait_s == 0.0
        assert policy.retried == []

    def test_the_bounds_are_class_variables(self) -> None:
        assert (RetryPolicy.ATTEMPTS_MIN, RetryPolicy.ATTEMPTS_MAX) == (1, 10)
        assert (RetryPolicy.WAIT_S_MIN, RetryPolicy.WAIT_S_MAX) == (0.0, 3600.0)
        assert (RetryPolicy.FACTOR_MIN, RetryPolicy.FACTOR_MAX) == (1.0, 10.0)
        assert (RetryPolicy.MAX_WAIT_S_MIN, RetryPolicy.MAX_WAIT_S_MAX) == (0.0, 3600.0)
        assert RetryPolicy.ERROR_PATTERN == r"SE[A-Za-z0-9]+"

    def test_full_valid_construction(self) -> None:
        policy = RetryPolicy.model_validate(
            {"attempts": 4, "wait-s": 1.5, "factor": 2.0, "wait-s-max": 60.0, "retried": ["SELockError"]}
        )
        assert policy.attempts == 4
        assert policy.wait_s == 1.5
        assert policy.factor == 2.0
        assert policy.max_wait_s == 60.0
        assert policy.retried == ["SELockError"]

    def test_the_python_names_build_the_same_model(self) -> None:
        by_name = RetryPolicy(attempts=4, wait_s=1.5, factor=2.0, max_wait_s=60.0, retried=["SELockError"])
        by_key = RetryPolicy.model_validate(
            {"attempts": 4, "wait-s": 1.5, "factor": 2.0, "wait-s-max": 60.0, "retried": ["SELockError"]}
        )
        assert by_name == by_key

    def test_none_becomes_the_default(self) -> None:
        policy = RetryPolicy.model_validate(
            {"attempts": None, "wait-s": None, "factor": None, "wait-s-max": None, "retried": None}
        )
        assert policy == RetryPolicy()

    @pytest.mark.parametrize("attempts", [1, 5, 10])
    def test_a_good_number_of_attempts_is_accepted(self, attempts: int) -> None:
        assert RetryPolicy.model_validate({"attempts": attempts}).attempts == attempts

    @pytest.mark.parametrize("wait_s", [0, 0.0, 2.5, 3600.0])
    def test_a_good_first_wait_is_accepted_as_a_float(self, wait_s: float) -> None:
        policy = RetryPolicy.model_validate({"wait-s": wait_s, "wait-s-max": 3600.0})
        assert policy.wait_s == wait_s
        assert isinstance(policy.wait_s, float)

    @pytest.mark.parametrize("factor", [1, 1.0, 2.5, 10.0])
    def test_a_good_factor_is_accepted_as_a_float(self, factor: float) -> None:
        policy = RetryPolicy.model_validate({"factor": factor})
        assert policy.factor == factor
        assert isinstance(policy.factor, float)

    @pytest.mark.parametrize("max_wait_s", [0, 0.0, 12.5, 3600.0])
    def test_a_good_longest_wait_is_accepted_as_a_float(self, max_wait_s: float) -> None:
        policy = RetryPolicy.model_validate({"wait-s-max": max_wait_s})
        assert policy.max_wait_s == max_wait_s
        assert isinstance(policy.max_wait_s, float)

    @pytest.mark.parametrize(
        ("retried", "expected"),
        [
            ([], []),
            (["SELockError"], ["SELockError"]),
            ([" SELockError ", "SEGit2Error"], ["SELockError", "SEGit2Error"]),
        ],
    )
    def test_good_retried_names_are_accepted_and_stripped(self, retried: List[str], expected: List[str]) -> None:
        assert RetryPolicy.model_validate({"retried": retried}).retried == expected

    @pytest.mark.parametrize(
        ("key", "value", "exception"),
        [
            ("attempts", 0, SERetryPolicyInvalidAttempts),
            ("attempts", 11, SERetryPolicyInvalidAttempts),
            ("attempts", True, SERetryPolicyInvalidAttempts),
            ("attempts", "2", SERetryPolicyInvalidAttempts),
            ("attempts", 2.0, SERetryPolicyInvalidAttempts),
            ("wait-s", -0.1, SERetryPolicyInvalidWaitS),
            ("wait-s", 3600.1, SERetryPolicyInvalidWaitS),
            ("wait-s", float("nan"), SERetryPolicyInvalidWaitS),
            ("wait-s", True, SERetryPolicyInvalidWaitS),
            ("wait-s", "1.0", SERetryPolicyInvalidWaitS),
            ("factor", 0.9, SERetryPolicyInvalidFactor),
            ("factor", 10.1, SERetryPolicyInvalidFactor),
            ("factor", float("nan"), SERetryPolicyInvalidFactor),
            ("factor", True, SERetryPolicyInvalidFactor),
            ("factor", "2", SERetryPolicyInvalidFactor),
            ("wait-s-max", -0.1, SERetryPolicyInvalidWaitSMax),
            ("wait-s-max", 3600.1, SERetryPolicyInvalidWaitSMax),
            ("wait-s-max", float("nan"), SERetryPolicyInvalidWaitSMax),
            ("wait-s-max", True, SERetryPolicyInvalidWaitSMax),
            ("wait-s-max", "60", SERetryPolicyInvalidWaitSMax),
            ("retried", "SELockError", SERetryPolicyInvalidRetried),
            ("retried", {"SELockError": 1}, SERetryPolicyInvalidRetried),
            ("retried", True, SERetryPolicyInvalidRetried),
            ("retried", [3], SERetryPolicyInvalidRetried),
            ("retried", [""], SERetryPolicyInvalidRetried),
            ("retried", ["ValueError"], SERetryPolicyInvalidRetried),
            ("retried", ["SE"], SERetryPolicyInvalidRetried),
            ("retried", ["SELock Error"], SERetryPolicyInvalidRetried),
            ("retried", ["SELockError", "SELockError"], SERetryPolicyInvalidRetried),
            ("retried", ["SELockError", " SELockError "], SERetryPolicyInvalidRetried),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as raised:
            RetryPolicy.model_validate({key: value})
        assert isinstance(raised.value, SEInvalidRetryPolicyException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(("wait_s", "max_wait_s"), [(1.0, 0.0), (10.0, 9.9)])
    def test_a_first_wait_above_the_longest_wait_is_refused(self, wait_s: float, max_wait_s: float) -> None:
        with pytest.raises(SERetryPolicyWaitAboveMax) as raised:
            RetryPolicy.model_validate({"wait-s": wait_s, "wait-s-max": max_wait_s})
        assert isinstance(raised.value, SEInvalidRetryPolicyException)

    def test_a_first_wait_equal_to_the_longest_wait_is_accepted(self) -> None:
        assert RetryPolicy.model_validate({"wait-s": 5.0, "wait-s-max": 5.0}).wait_s == 5.0

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RetryPolicy.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        policy = RetryPolicy(attempts=3, wait_s=0.5, factor=2.0, max_wait_s=4.0, retried=["SELockError"])
        data = policy.model_dump(by_alias=True)
        assert list(data) == ["attempts", "wait-s", "factor", "wait-s-max", "retried"]
        assert RetryPolicy.model_validate(data) == policy

    def test_the_model_is_frozen(self) -> None:
        policy = RetryPolicy()
        with pytest.raises(ValidationError):
            policy.attempts = 2

    @pytest.mark.parametrize(
        ("listed", "error"),
        [
            ("SELockTimeoutError", SELockTimeoutError("c.", "a.")),
            ("SELockError", SELockTimeoutError("c.", "a.")),
            ("SELockError", SELockError("c.", "a.")),
        ],
    )
    def test_an_error_of_a_listed_class_or_base_class_is_retried(self, listed: str, error: BaseException) -> None:
        assert RetryPolicy(retried=[listed]).retries(error) is True

    @pytest.mark.parametrize(
        ("retried", "error"),
        [
            ([], SELockTimeoutError("c.", "a.")),
            (["SELockTimeoutError"], SELockUnavailableError("c.", "a.")),
            (["SELockTimeoutError"], SELockError("c.", "a.")),
            (["SELockError"], ValueError("bad")),
        ],
    )
    def test_an_unlisted_error_is_not_retried(self, retried: List[str], error: BaseException) -> None:
        assert RetryPolicy(retried=retried).retries(error) is False

    @pytest.mark.parametrize("error", [KeyboardInterrupt(), SystemExit(), CancelledError()])
    def test_an_interruption_is_never_retried_even_when_its_name_is_listed(self, error: BaseException) -> None:
        policy = RetryPolicy.model_construct(retried=[type(error).__name__, "BaseException"])
        assert policy.retries(error) is False

    @pytest.mark.parametrize(
        ("retries_made", "expected"),
        [(0, 0.5), (1, 1.0), (2, 2.0), (3, 3.0), (4, 3.0)],
    )
    def test_each_wait_grows_by_the_factor_up_to_the_longest_wait(self, retries_made: int, expected: float) -> None:
        policy = RetryPolicy(attempts=10, wait_s=0.5, factor=2.0, max_wait_s=3.0)
        assert policy.wait_for(retries_made) == expected

    @pytest.mark.parametrize(
        ("asked_s", "expected"),
        [(0, 0.0), (0.25, 0.25), (2.5, 2.5), (3.0, 3.0), (90.0, 3.0)],
    )
    def test_an_asked_wait_is_used_instead_and_still_capped(self, asked_s: float, expected: float) -> None:
        policy = RetryPolicy(attempts=3, wait_s=0.5, factor=2.0, max_wait_s=3.0)
        assert policy.wait_for(1, asked_s) == expected

    @pytest.mark.parametrize("asked_s", [None, -1.0, -0.001])
    def test_a_missing_or_negative_asked_wait_is_ignored(self, asked_s: Optional[float]) -> None:
        policy = RetryPolicy(attempts=3, wait_s=0.5, factor=2.0, max_wait_s=3.0)
        assert policy.wait_for(1, asked_s) == 1.0
