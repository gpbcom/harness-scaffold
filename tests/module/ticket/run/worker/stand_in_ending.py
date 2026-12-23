from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class StandInEndingAdapter(StandInWorkerAdapter):
    """A stand-in worker adapter whose agent of some tasks ends out of turns, or of context, a set number of times.

    Attributes:
        TURN_TEXT (ClassVar[str]): What an agent that ends out of turns prints, with no answer.
        CONTEXT_TEXT (ClassVar[str]): What an agent that ends out of context prints, with no answer.
        ENDING_SCRIPT (ClassVar[str]): The Python source of the process of a task that ends.
        endings (Dict[str, int]): For each task that ends, how many of its runs end without an answer.
        text (str): What a run that ends prints.
        task_files (Dict[str, List[str]]): The files of each task, written by every run that ends.
        logger (Logger): Logger instance.

    Notes:
        - The runs of a task that ends are counted in a file of ``folder``, then the agent answers done.
        - Every run writes the files of its task in its working folder, so that the worktree holds earlier work.
        - A task that does not end runs as in ``StandInWorkerAdapter``.
    """

    TURN_TEXT: ClassVar[str] = "Error: Reached max turns (30)."
    CONTEXT_TEXT: ClassVar[str] = "Error: the prompt is too long for the context window."
    ENDING_SCRIPT: ClassVar[str] = """\
import json, sys
from pathlib import Path

folder = Path(sys.argv[1])
task = sys.argv[2]
times = int(sys.argv[3])
text = sys.argv[4]
files = sys.argv[5:]
sys.stdin.read()
counter = folder / ("ending-" + task + ".txt")
number = int(counter.read_text(encoding="utf-8")) if counter.exists() else 0
counter.write_text(str(number + 1), encoding="utf-8")
for name in files:
    target = Path(name)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("# " + task + "\\n", encoding="utf-8")
if number < times:
    print(text)
else:
    print(json.dumps({"status": "done"}))
"""

    def __init__(
        self,
        folder: Path,
        checkout: Path,
        tasks: List[PlanTask],
        endings: Dict[str, int],
        text: Optional[str] = None,
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(folder, checkout, tasks, steps)
        self.logger = logger if logger else getLogger(__name__)
        self.endings = dict(endings)
        self.text = text if text is not None else self.TURN_TEXT
        self.task_files = {task.id: list(task.files) for task in tasks}

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        found = re.search(r"^Task:\s*([^\s:]+)", request.prompt, re.MULTILINE)
        task = found.group(1) if found else ""
        if task not in self.endings:
            return super()._headless_command(executable, request, model)
        self.requests.append(request)
        arguments = [str(self.folder), task, str(self.endings[task]), self.text, *self.task_files[task]]
        return self._headless([executable, "-c", self.ENDING_SCRIPT, *arguments], request, request.prompt)

    def ran(self, task: str) -> int:
        """Count the runs of a task that ends, zero when it never ran."""
        counter = self.folder / f"ending-{task}.txt"
        return int(counter.read_text(encoding="utf-8")) if counter.exists() else 0

    def prompts(self, task: str) -> List[str]:
        """List the prompts of the runs of one task, in order."""
        return [request.prompt for request in self.requests if f"Task: {task}" in request.prompt]
