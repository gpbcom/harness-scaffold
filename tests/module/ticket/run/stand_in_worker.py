from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class StandInWorkerAdapter(StandInAiToolAdapter):
    """A stand-in AI tool that starts a real process, changes files in its working folder and answers as an agent.

    Attributes:
        WORKER_SCRIPT (ClassVar[str]): The Python source of the process.
        LOG_NAME (ClassVar[str]): The name of the log file in ``folder``.
        SCENARIO_NAME (ClassVar[str]): The name of the scenario file in ``folder``.
        folder (Path): The folder of the scenario, the log and the counters, outside the checkout.
        checkout (Path): The main checkout.
        requests (List[AgentRequest]): Every request the adapter was asked to run, in order.
        logger (Logger): Logger instance.
    """

    LOG_NAME: ClassVar[str] = "runs.jsonl"
    SCENARIO_NAME: ClassVar[str] = "scenario.json"
    WORKER_SCRIPT: ClassVar[str] = """\
import json, os, re, subprocess, sys, time
from pathlib import Path

folder = Path(sys.argv[1])
scenario = json.loads((folder / sys.argv[2]).read_text(encoding="utf-8"))
prompt = sys.stdin.read()
agent = re.search(r"^Agent:\\s*(\\S+)", prompt, re.MULTILINE).group(1)
task = re.search(r"^Task:\\s*([^\\s:]+)", prompt, re.MULTILINE).group(1)
key = "integrator" if agent == "integrator" else task
counter = folder / ("count-" + key + ".txt")
lock = folder / ("count-" + key + ".lock")
while True:  # The reviewers of a group's tickets share one key: the count is updated under a lock.
    try:
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        break
    except FileExistsError:
        time.sleep(0.005)
try:
    number = int(counter.read_text(encoding="utf-8")) if counter.exists() else 0
    staged = folder / ("count-" + key + "." + str(os.getpid()) + ".tmp")
    staged.write_text(str(number + 1), encoding="utf-8")
    os.replace(staged, counter)
finally:
    lock.unlink()
steps = scenario["steps"].get(key, [])
if number < len(steps):
    step = steps[number]
elif agent == "reviewer":
    step = {"answer": {"verdict": "approve", "findings": []}}
elif agent == "explainer":
    step = {"answer": {
        "explain": "# Explanation of the ticket\\n\\nHow it works.\\n",
        "implementation": "# Implementation of the ticket\\n\\nWhy it is built this way.\\n",
    }}
else:
    text = "# " + task + "\\n"
    step = {"write": {name: text for name in scenario["files"].get(task, [])}}
log = folder / scenario["log"]


def record(event):
    line = {"event": event, "task": task, "agent": agent, "folder": os.getcwd()}
    with open(log, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(line) + "\\n")


def put(base, files):
    for name, text in files.items():
        target = Path(base) / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.unlink(missing_ok=True)  # Windows refuses to rewrite a hidden file, as Git's .git is there.
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)


record("start")
time.sleep(step.get("sleep-s", 0))
put(os.getcwd(), step.get("write", {}))
put(scenario["checkout"], step.get("checkout", {}))
if step.get("commit"):
    subprocess.run(["git", "add", "-A"], check=True, capture_output=True)
    subprocess.run(
        ["git", "-c", "user.name=Stand In", "-c", "user.email=stand-in@example.com",
         "commit", "-q", "--allow-empty", "-m", "Work of " + key],
        check=True,
        capture_output=True,
    )
record("end")
print(json.dumps(step.get("answer", {"status": "done"})))
"""

    def __init__(
        self,
        folder: Path,
        checkout: Path,
        tasks: List[PlanTask],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(script=self.WORKER_SCRIPT)
        self.logger = logger if logger else getLogger(__name__)
        self.folder = folder
        self.checkout = checkout
        self.requests: List[AgentRequest] = []
        folder.mkdir(parents=True, exist_ok=True)
        files: Dict[str, JsonValue] = {task.id: list(task.files) for task in tasks}
        scenario = {"log": self.LOG_NAME, "checkout": str(checkout), "files": files, "steps": steps or {}}
        (folder / self.SCENARIO_NAME).write_text(json.dumps(scenario, ensure_ascii=False), encoding="utf-8")

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.requests.append(request)
        return self._headless(
            [executable, "-c", self.script, str(self.folder), self.SCENARIO_NAME], request, request.prompt
        )

    def runs(self) -> List[Dict[str, JsonValue]]:
        """Read the log lines in order, empty when nothing ran."""
        path = self.folder / self.LOG_NAME
        if not path.exists():
            return []
        lines = path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines if line.strip()]
