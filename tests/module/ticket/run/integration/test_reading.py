from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.ownership.ownership import GuardOwnershipHook
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

TASKS = ("K01", "K02")


class TestOneReadingOfTheGlobs:
    def _tasks(self) -> List[PlanTask]:
        return [
            a_task("K01", files=["src/{app,extra}.py", "docs/{one,two}/*.md"]),
            a_task("K02", files=["tests/**/test_*.py", "assets/data"]),
        ]

    def _hook_owner(self, root: Path, path: str) -> Optional[str]:
        """The task the hook says owns the path: the one named when another task of the wave writes it."""
        TicketPlanFile(root / "docs" / "tickets" / TICKET).write("A title", self._tasks())
        owners: List[str] = []
        for writer in TASKS:
            worktree = root.parent / f".{root.name}{WorktreeFolder.SUFFIX}" / f"{TICKET}-{writer}"
            worktree.mkdir(parents=True, exist_ok=True)
            hook_event = HookEvent(
                name=HookName.GUARD_OWNERSHIP, tool="claude-code", cwd=str(worktree), paths=[path], agent_id=None
            )
            decision = asyncio.run(GuardOwnershipHook().decide(hook_event, RuleHooksConfig()))
            if decision.verdict == HookVerdict.REFUSE:
                owners.extend(
                    task for task in TASKS if task != writer and f"owned by the task {task}" in decision.messages[0]
                )
        return owners[0] if len(set(owners)) == 1 else None

    def _integration_owner(self, tmp_path: Path, path: str) -> Optional[str]:
        """The task whose hand-off the integration applies to the checkout when it writes the path."""
        integrated: List[str] = []
        for writer in TASKS:
            root = SampleRepository().create(tmp_path / writer)
            tasks = self._tasks()
            recorder = JournalRecorder(root / ".git", TICKET)
            recorder.begin(
                ["src/app.py"],
                [task.model_dump(mode="json", by_alias=True) for task in tasks],
            )
            progress_folder = tmp_path / writer / "progress"
            progress_folder.mkdir()
            progress = TicketProgressFile(progress_folder)
            progress.create()
            adapter = StandInWorkerAdapter(tmp_path / writer / "stand-in", root, tasks, None)
            integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
            folder = WorktreeFolder(root, TICKET)
            worktree = asyncio.run(folder.create(writer))
            target = worktree.path / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("VALUE = 1\n", encoding="utf-8")
            handoff = asyncio.run(HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE))
            asyncio.run(folder.remove(worktree))
            recorder.task_started(writer)
            recorder.task_ended(writer, JournalTaskState.HANDED_OFF, handoff.patch)
            refused = asyncio.run(integration.integrate([writer]))
            applied = root / path
            if refused == [] and applied.is_file() and applied.read_text(encoding="utf-8") == "VALUE = 1\n":
                integrated.append(writer)
        return integrated[0] if len(integrated) == 1 else None

    @pytest.mark.parametrize(
        ("path", "owner"),
        [
            ("src/app.py", "K01"),
            ("src/extra.py", "K01"),
            ("docs/two/page.md", "K01"),
            ("tests/test_top.py", "K02"),
            ("tests/unit/deep/test_deep.py", "K02"),
            ("assets/data/deep/file.bin", "K02"),
            ("docs/three/page.md", None),
            ("tests/unit/helper.py", None),
            ("other/file.py", None),
        ],
    )
    def test_the_hook_and_the_integration_give_a_path_to_the_same_task(
        self, tmp_path: Path, path: str, owner: Optional[str]
    ) -> None:
        root = SampleRepository().create(tmp_path / "hook")

        assert self._hook_owner(root, path) == owner
        assert self._integration_owner(tmp_path, path) == owner
