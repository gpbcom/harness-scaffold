from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Callable, NoReturn, Optional, Union

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.exception import SEException
from hscaffold.core.http.exception import SEHttpError
from hscaffold.model.core.call.policy.policy import RetryPolicy


class AdapterCallGuard(AsyncCallGuard):
    """The call guard of the HTTP clients of the adapters.

    Attributes:
        failure (Callable[[SEHttpError], SEException]): Builds the adapter's error of a failed exchange.
        target (Type[SEException]): The family of the HTTP errors, ``SEHttpError``.
        mapped (Tuple[Type[SEException], ...]): The error types that are turned into another, ``(SEHttpError,)``.
        policy (Union[str, RetryPolicy, None]): The retry policy, its key in app.yaml, or ``None`` for one attempt.
        cause (Optional[str]): Always ``None``, the adapter's error states its own cause.
        action (Optional[str]): Always ``None``, the adapter's error states its own action.
        policies (RetryPolicyFile): The reader of the policies that are named by a key.
        logger (Logger): The logger of the guard.

    Notes:
        - The adapters' errors are not built from ``(cause, action)`` alone, so a callable builds them.
        - **No log holds the arguments of a call, its result or the message of an error.**
    """

    def __init__(
        self,
        failure: Callable[[SEHttpError], SEException],
        policy: Union[str, RetryPolicy, None] = None,
        policies: Optional[RetryPolicyFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create a guard, reading nothing.

        Args:
            failure (Callable[[SEHttpError], SEException]): Builds the adapter's error of a failed exchange.
            policy (Union[str, RetryPolicy, None]): The retry policy, its key, or ``None`` for one attempt.
            policies (Optional[RetryPolicyFile]): The reader of the named policies, the shipped app.yaml by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(SEHttpError, policy, mapped=(SEHttpError,), policies=policies)
        self.failure = failure
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _raise_failure(self, name: str, error: Exception) -> NoReturn:
        """Raise the error of a call that failed for good.

        Args:
            name (str): The qualified name of the decorated function.
            error (Exception): The error of the last attempt.

        Raises:
            SEException: The error ``failure`` builds, from the caught one, when it is an ``SEHttpError``.
            Exception: The caught error itself, when it is not an ``SEHttpError``.
        """
        if isinstance(error, SEHttpError):
            self.logger.error("%s failed for good: %s.", name, type(error).__name__)
            raise self.failure(error) from error
        self.logger.error("%s raised %s, passed on unchanged.", name, type(error).__name__)
        raise error
