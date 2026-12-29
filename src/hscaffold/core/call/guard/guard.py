from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import NoReturn, Optional, Tuple, Type, Union

# First-party imports
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.exception import SEException
from hscaffold.model.core.call.policy.policy import RetryPolicy


class CallGuard:
    """The base of the call guards, which maps errors and applies the retry policy.

    Attributes:
        target (Type[SEException]): The family of the error raised when a call fails for good.
        policy (Union[str, RetryPolicy, None]): The retry policy, its key in app.yaml, or ``None`` for one attempt.
        cause (Optional[str]): The cause of the target error, the one of the caught error when ``None``.
        action (Optional[str]): The action of the target error, the one of the caught error when ``None``.
        mapped (Tuple[Type[SEException], ...]): The error types that are turned into the target.
        policies (RetryPolicyFile): The reader of the policies that are named by a key.
        logger (Logger): The logger of the guard.

    Notes:
        - It has no ``__call__``: its two forms add it, and only their loop and their wait differ.
        - Only an ``Exception`` reaches the helpers, so an interruption or a cancellation passes on its own.
        - **No log holds the arguments of a call, its result or the message of an error.**
    """

    def __init__(
        self,
        target: Type[SEException],
        policy: Union[str, RetryPolicy, None] = None,
        cause: Optional[str] = None,
        action: Optional[str] = None,
        mapped: Tuple[Type[SEException], ...] = (SEException,),
        policies: Optional[RetryPolicyFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create a guard, reading nothing.

        Args:
            target (Type[SEException]): The family of the error raised when a call fails for good.
            policy (Union[str, RetryPolicy, None]): The retry policy, its key, or ``None`` for one attempt.
            cause (Optional[str]): The cause of the target error, the caught one by default.
            action (Optional[str]): The action of the target error, the caught one by default.
            mapped (Tuple[Type[SEException], ...]): The error types that are turned into the target.
            policies (Optional[RetryPolicyFile]): The reader of the named policies, the shipped app.yaml by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.target = target
        self.policy = policy
        self.cause = cause
        self.action = action
        self.mapped = mapped
        self.policies = policies if policies else RetryPolicyFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _policy(self) -> RetryPolicy:
        """Give the retry policy of one call, to be resolved before its first attempt.

        Returns:
            RetryPolicy: The given policy, the one of the given key, or one attempt when there is none.

        Raises:
            SECallPolicyInvalid: If the policy of the key cannot be read.
        """
        if isinstance(self.policy, str):
            self.logger.debug("Resolving the retry policy %s.", self.policy)
            return self.policies.policy(self.policy)
        self.logger.debug("Resolving the retry policy the guard was made with.")
        return RetryPolicy() if self.policy is None else self.policy

    def _next_wait_s(self, name: str, policy: RetryPolicy, error: Exception, attempt: int) -> Optional[float]:
        """Decide whether a failed attempt is retried, and how long to wait first.

        Args:
            name (str): The qualified name of the decorated function.
            policy (RetryPolicy): The policy of the call.
            error (Exception): The error the attempt raised.
            attempt (int): The number of the failed attempt, from 1.

        Returns:
            Optional[float]: The seconds to wait before the next attempt, or ``None`` when there is none.
        """
        if attempt >= policy.attempts or not policy.retries(error):
            self.logger.debug("Not retrying %s after attempt %d.", name, attempt)
            return None
        asked = getattr(error, "wait_s", None)
        asked_s = asked if isinstance(asked, (int, float)) and not isinstance(asked, bool) else None
        wait_s = policy.wait_for(attempt - 1, asked_s)
        self.logger.warning(
            "Retrying %s after %s: attempt %d of %d in %.3f s.",
            name,
            type(error).__name__,
            attempt + 1,
            policy.attempts,
            wait_s,
        )
        return wait_s

    def _raise_failure(self, name: str, error: Exception) -> NoReturn:
        """Raise the error of a call that failed for good.

        Args:
            name (str): The qualified name of the decorated function.
            error (Exception): The error of the last attempt.

        Raises:
            SEException: The target error, from the caught one, when the caught one is mapped.
            Exception: The caught error itself, when it is of the target family or is not mapped.
        """
        if isinstance(error, self.target) or not isinstance(error, self.mapped):
            self.logger.error("%s raised %s, passed on unchanged.", name, type(error).__name__)
            raise error
        self.logger.error("%s failed for good: %s.", name, type(error).__name__)
        raise self.target(
            self.cause if self.cause else error.cause, self.action if self.action else error.action
        ) from error
