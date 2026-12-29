from __future__ import annotations

# Standard library imports
import time
from functools import wraps
from logging import Logger, getLogger
from typing import Callable, Optional, ParamSpec, Tuple, Type, TypeVar, Union

# First-party imports
from hscaffold.core.call.guard.guard import CallGuard
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.exception import SEException
from hscaffold.model.core.call.policy.policy import RetryPolicy

ParamsT = ParamSpec("ParamsT")
ResultT = TypeVar("ResultT")


class SyncCallGuard(CallGuard):
    """The call guard that decorates a function or a method that is not a coroutine.

    Attributes:
        logger (Logger): The logger of the guard.

    Notes:
        - A wait blocks the calling thread.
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
        super().__init__(target, policy, cause, action, mapped, policies)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def __call__(self, function: Callable[ParamsT, ResultT]) -> Callable[ParamsT, ResultT]:
        """Decorate a function, so that its errors are mapped and its retry policy applied.

        Args:
            function (Callable[ParamsT, ResultT]): The function or method to guard.

        Returns:
            Callable[ParamsT, ResultT]: The guarded function, with the same names, parameters and result.
        """

        @wraps(function)
        def guarded(*args: ParamsT.args, **kwargs: ParamsT.kwargs) -> ResultT:
            """Make the attempts of one call of the decorated function.

            Args:
                args (ParamsT.args): The positional arguments of the call.
                kwargs (ParamsT.kwargs): The keyword arguments of the call.

            Returns:
                ResultT: The result of the first attempt that succeeds.

            Raises:
                SECallPolicyInvalid: If the policy of the guard's key cannot be read.
                SEException: The target error, when the call fails for good with a mapped error.
                Exception: The caught error itself, when it is of the target family or is not mapped.
            """
            policy = self._policy()
            name = function.__qualname__
            attempt = 1
            while True:
                self.logger.debug("Calling %s, attempt %d of %d.", name, attempt, policy.attempts)
                try:
                    return function(*args, **kwargs)
                except Exception as error:
                    wait_s = self._next_wait_s(name, policy, error, attempt)
                    if wait_s is None:
                        self._raise_failure(name, error)
                time.sleep(wait_s)
                attempt += 1

        self.logger.debug("Guarding %s.", function.__qualname__)
        return guarded
