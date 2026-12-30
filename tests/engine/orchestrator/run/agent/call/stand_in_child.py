"""One ``OneShotAgent`` call in a process of its own, against a provider of one request a minute.

Arguments: the project, the credit folder, the journal home, the task, the file to write once ready, the file to wait
for before calling, and the file the agent writes its start and end times to.
"""

from __future__ import annotations

# Standard library imports
import asyncio
import json
import runpy
import sys
import time
from pathlib import Path

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.call import OneShotAgent
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind

if __name__ == "__main__":
    project, credits_folder, home = (Path(argument) for argument in sys.argv[1:4])
    task = sys.argv[4]
    ready, go, times = (Path(argument) for argument in sys.argv[5:8])
    here = Path(__file__).resolve()
    sys.path.insert(0, str(here.parents[6]))
    verdict = runpy.run_path(str(here.parent / "verdict" / "stand_in_verdict.py"))["StandInVerdict"]
    tool = runpy.run_path(str(here.parents[1] / "stand_in_ai_tool.py"))["StandInAiToolAdapter"]
    script = (
        "import json, time\n"
        "started = time.time()\n"
        "time.sleep(1.0)\n"
        f"open({str(times)!r}, 'w', encoding='utf-8').write(json.dumps([started, time.time()]))\n"
        "print(json.dumps({'verdict': 'good'}))"
    )
    budgets = {"stand-in": {"requests-per-minute": 1}}
    config = HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "gemini", "scope": "project"}],
            "modules": {"tickets": True},
            "orchestrator": {"credit": {"budgets": budgets}},
        }
    )
    credit = CreditCheck(CreditPolicy.model_validate({"budgets": budgets}), folder=credits_folder, poll_interval_s=0.05)
    call = OneShotAgent(
        AgentKind.IMPLEMENTER,
        task,
        "Judge the work.",
        verdict,
        config,
        project,
        routing=AgentRouting(config, adapters={"gemini": tool(script=script)}),
        throttle=MachineThrottle(None, str(project.resolve()), credit=credit, folder=home / "throttle"),
        credit=credit,
        journal=CallJournal(project, home=home),
    )
    ready.write_text("ready", encoding="utf-8")
    while not go.exists():
        time.sleep(0.02)
    asyncio.run(call.execute())
    assert call.answer is not None
    print(json.dumps({"verdict": call.answer.verdict, "waited-s": call.waited_s}), flush=True)
