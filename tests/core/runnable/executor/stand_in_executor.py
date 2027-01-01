from __future__ import annotations

# Standard library imports
import asyncio
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable, List, ParamSpec, TypeVar

ParamsT = ParamSpec("ParamsT")
ResultT = TypeVar("ResultT")


class StandInExecutor(ThreadPoolExecutor):
    """An executor that runs nothing: it records each call handed to it and refuses it.

    Attributes:
        refused (List[str]): The name of every call refused, in order.
    """

    def __init__(self) -> None:
        super().__init__(max_workers=1)
        self.refused: List[str] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    def install(self) -> None:
        asyncio.get_running_loop().set_default_executor(self)

    def submit(
        self, fn: Callable[ParamsT, ResultT], /, *args: ParamsT.args, **kwargs: ParamsT.kwargs
    ) -> Future[ResultT]:
        name = getattr(fn, "__qualname__", repr(fn))
        self.refused.append(name)
        raise RuntimeError(f"No work may be handed to a thread: {name}.")
