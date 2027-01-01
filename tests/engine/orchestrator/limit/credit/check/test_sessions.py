from __future__ import annotations

import asyncio
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import ClassVar, List

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.provider import ProviderBudget
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from tests.engine.orchestrator.limit.credit.check.stand_in_provider import StandInProvider


class TestCreditCheckSessions:
    RUN_SCRIPT: ClassVar[str] = """
import asyncio, json, sys, time, urllib.error, urllib.request
from pathlib import Path
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck

args = json.loads(sys.argv[1])
check = CreditCheck(
    CreditPolicy(budgets={"stand-in": {"requests-per-minute": 30}}),
    folder=Path(args["folder"]),
    poll_interval_s=0.05,
)
state = {"failed": 0, "done": 0, "granted_at": 0.0}


def post(path, rate):
    request = urllib.request.Request(
        args["url"] + path,
        data=json.dumps({"requests-per-minute": rate}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


async def agent(number):
    share = CreditShare(requests_per_minute=args["share"], tokens_per_minute=0)
    grant = await check.take("stand-in", "task-%d" % number, share, timeout_s=60)
    state["granted_at"] = time.time()
    if args["mode"] == "hold":
        print("held", flush=True)
        await asyncio.sleep(120)
        return
    if args["mode"] == "load":
        if post("/begin", args["share"]) == 429:
            state["failed"] += 1
        else:
            await asyncio.sleep(0.3)
            post("/end", args["share"])
    await asyncio.sleep(0.0)
    check.give_back(grant)
    state["done"] += 1


async def main():
    await asyncio.gather(*(agent(number) for number in range(args["agents"])))


asyncio.run(main())
print(json.dumps({"failed": state["failed"], "done": state["done"], "granted-at": state["granted_at"]}), flush=True)
"""

    def _start(self, folder: Path, url: str, mode: str, agents: int, share: int) -> subprocess.Popen[str]:
        arguments = json.dumps({"folder": str(folder), "url": url, "mode": mode, "agents": agents, "share": share})
        return subprocess.Popen([sys.executable, "-c", self.RUN_SCRIPT, arguments], stdout=subprocess.PIPE, text=True)

    def _policy(self) -> CreditPolicy:
        return CreditPolicy(
            budgets=[
                ProviderBudget(provider="stand-in", budget=CreditBudget.model_validate({"requests-per-minute": 30}))
            ]
        )

    def test_two_runs_sharing_one_credit_check_are_never_refused_by_the_provider(self, tmp_path: Path) -> None:
        provider = StandInProvider(rate_per_minute=30)
        provider.listen()
        children: List[subprocess.Popen[str]] = []
        try:
            for _ in range(2):
                children.append(self._start(tmp_path, provider.url, "load", 3, 10))
            outputs = [child.communicate(timeout=180)[0] for child in children]
            assert [child.returncode for child in children] == [0, 0]
            results = [json.loads(output.strip().splitlines()[-1]) for output in outputs]
            assert [result["failed"] for result in results] == [0, 0]
            assert [result["done"] for result in results] == [3, 3]
            assert provider.rejected == 0
            assert provider.accepted == 6
            assert provider.peak_load <= 30
        finally:
            for child in children:
                child.kill()
                child.wait()
            provider.close()

    def test_a_rate_limit_met_by_one_run_holds_back_the_next_run(self, tmp_path: Path) -> None:
        check = CreditCheck(self._policy(), folder=tmp_path, poll_interval_s=0.05)
        child = None
        try:
            reported_at = time.time()
            check.report_rate_limit("stand-in", delay_s=2.0)
            child = self._start(tmp_path, "http://127.0.0.1:1", "stamp", 1, 10)
            output = child.communicate(timeout=120)[0]
            assert child.returncode == 0
            result = json.loads(output.strip().splitlines()[-1])
            assert result["done"] == 1
            assert result["granted-at"] >= reported_at + 2.0
        finally:
            if child is not None:
                child.kill()
                child.wait()

    def test_the_share_of_a_killed_holder_is_released_for_the_next_agent(self, tmp_path: Path) -> None:
        check = CreditCheck(self._policy(), folder=tmp_path, poll_interval_s=0.05)
        child = self._start(tmp_path, "http://127.0.0.1:1", "hold", 1, 30)
        try:
            assert child.stdout is not None
            assert child.stdout.readline().strip() == "held"
            outcome = check.try_take(
                "stand-in", "parent-task", CreditShare(requests_per_minute=10, tokens_per_minute=0)
            )
            assert isinstance(outcome, CreditWait)
            assert outcome.reason == CreditWaitReason.REQUESTS_SPENT
            child.kill()
            child.wait()
            grant = asyncio.run(
                check.take(
                    "stand-in", "parent-task", CreditShare(requests_per_minute=10, tokens_per_minute=0), timeout_s=10
                )
            )
            assert grant.share_id is not None
        finally:
            child.kill()
            child.wait()
