from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class StandInLimitedTool(StandInWorkerAdapter):
    """A stand-in AI tool whose provider answers with a rate limit when too many agents run at once.

    Attributes:
        LIMITED_MARK (ClassVar[str]): What the process writes on its error output when it is over the limit.
        GAUGE_SCRIPT (ClassVar[str]): The source run before the worker's, which counts the running agents.
        gauge (Path): The folder of one file per running agent, shared by every instance of a test.
        limit (int): How many agents the provider takes at once.
        check (Optional[CreditCheck]): The check whose live shares are read at each start.
        limited (List[str]): The task of each rate-limit answer.
        holders (List[List[str]]): The tasks holding a live share at each start, when ``check`` is given.
        logger (Logger): Logger instance.
    """

    LIMITED_MARK: ClassVar[str] = "rate-limit-answer"
    GAUGE_SCRIPT: ClassVar[str] = """\
import atexit, os, sys
from pathlib import Path

gauge = Path(sys.argv[3])
gauge.mkdir(parents=True, exist_ok=True)
marker = gauge / ("running-" + str(os.getpid()))
marker.touch()
atexit.register(marker.unlink)
if len(list(gauge.glob("running-*"))) > int(sys.argv[4]):
    print("rate-limit-answer", file=sys.stderr)
"""

    def __init__(
        self,
        folder: Path,
        checkout: Path,
        tasks: List[PlanTask],
        gauge: Path,
        limit: int,
        check: Optional[CreditCheck] = None,
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(folder, checkout, tasks, steps)
        self.logger = logger if logger else getLogger(__name__)
        self.gauge = gauge
        self.limit = limit
        self.check = check
        self.limited: List[str] = []
        self.holders: List[List[str]] = []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        if self.check is not None:
            self.holders.append([grant.task for grant in self.check.shares(self.ID)])
        arguments = [str(self.folder), self.SCENARIO_NAME, str(self.gauge), str(self.limit)]
        return self._headless([executable, "-c", self.GAUGE_SCRIPT + self.script, *arguments], request, request.prompt)

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        output = super().read_output(stdout, stderr, exit_code)
        if self.LIMITED_MARK not in stderr:
            return output
        self.limited.append(self.requests[-1].task_id)
        self.logger.warning("The stand-in provider answered with a rate limit.")
        return output.model_copy(update={"rate_limited": True})
