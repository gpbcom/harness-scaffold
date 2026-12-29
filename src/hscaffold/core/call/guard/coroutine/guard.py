from __future__ import annotations

# Standard library imports
import asyncio
from functools import wraps
from logging import Logger, getLogger
from typing import Callable, Coroutine, Optional, ParamSpec, Tuple, Type, TypeVar, Union

# First-party imports
from hscaffold.core.call.guard.guard import CallGuard
from hscaffold.core.call.policy.file import RetryPolicyFile
from hscaffold.core.exception import SEException
from hscaffold.model.core.call.policy.policy import RetryPolicy

ParamsT = ParamSpec("ParamsT")
ResultT = TypeVar("ResultT")


class AsyncCallGuard(CallGuard):
    """The call guard of a coroutine function or method.

    Attributes:
        target (Type[SEException]): The family of the error raised when a call fails for good.
        policy (Union[str, RetryPolicy, None]): The retry policy, its key in app.yaml, or ``None`` for one attempt.
        cause (Optional[str]): The cause of the target error, the one of the caught error when ``None``.
        action (Optional[str]): The action of the target error, the one of the caught error when ``None``.
        mapped (Tuple[Type[SEException], ...]): The error types that are turned into the target.
        policies (RetryPolicyFile): The reader of the policies that are named by a key.
        logger (Logger): The logger of the guard.

    Notes:
        - It waits with ``asyncio.sleep``, so other coroutines run meanwhile.
        - **A cancellation, during an attempt or a wait, ends the call at once.**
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

    def __call__(
        self, function: Callable[ParamsT, Coroutine[None, None, ResultT]]
    ) -> Callable[ParamsT, Coroutine[None, None, ResultT]]:
        """Decorate a coroutine function with the error mapping and the retry policy.

        Args:
            function (Callable[ParamsT, Coroutine[None, None, ResultT]]): The coroutine function to guard.

        Returns:
            Callable[ParamsT, Coroutine[None, None, ResultT]]: The guarded function, with the same signature.
        """
        self.logger.debug("Guarding %s.", function.__qualname__)

        @wraps(function)
        async def wrapper(*args: ParamsT.args, **kwargs: ParamsT.kwargs) -> ResultT:
            """Await the guarded function until it succeeds or fails for good.

            Args:
                args (ParamsT.args): The positional arguments of the function.
                kwargs (ParamsT.kwargs): The keyword arguments of the function.

            Returns:
                ResultT: The result of the successful attempt.

            Raises:
                SECallPolicyInvalid: If the policy of the key cannot be read.
                SEException: The target error, when a mapped error fails for good.
                Exception: The caught error itself, when it is of the target family or is not mapped.
            """
            policy = self._policy()
            attempt = 1
            while True:
                self.logger.debug("Attempt %d of %s.", attempt, function.__qualname__)
                try:
                    return await function(*args, **kwargs)
                except Exception as error:
                    wait_s = self._next_wait_s(function.__qualname__, policy, error, attempt)
                    if wait_s is None:
                        self._raise_failure(function.__qualname__, error)
                await asyncio.sleep(wait_s)
                attempt += 1

        return wrapper
