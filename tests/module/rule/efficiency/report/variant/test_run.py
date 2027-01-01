from __future__ import annotations

# Standard library imports
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.journal.shaping.shaping import StepShapingBuilder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.module.rule.efficiency.step.step import StepFigures
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.rule.efficiency.report.variant.variant import VariantComparison
from tests.module.rule.efficiency.report.variant.stand_in_tool import StandInToolReader


class TestStandInRun:
    TICKET: ClassVar[str] = "T9.99"
    PACK_HASH: ClassVar[str] = "sha256:" + "a" * 64
    PLAN: ClassVar[List[Dict[str, JsonValue]]] = [
        {"id": "K01", "title": "One", "brief": "Build K01."},
        {"id": "K02", "title": "Two", "brief": "Build K02."},
    ]

    def _write(self, root: Path, name: str, text: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _digest(self, path: Path) -> str:
        return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()

    def test_each_step_records_what_shaped_it_and_a_report_compares_the_overrides(self, tmp_path: Path) -> None:
        pin = PackPin.model_validate(
            {
                "kind": "workflow",
                "name": "team-flow",
                "source": "https://example.com/team-flow.git",
                "version": "1.2.0",
                "engine": ">=0.4,<0.6",
                "signature": "unsigned",
                "hash": self.PACK_HASH,
            }
        )
        overrides = [
            self._write(tmp_path, "overrides/strict.yaml", "secret-strict-override\n"),
            self._write(tmp_path, "overrides/loose.yaml", "secret-loose-override\n"),
        ]
        variant = self._write(tmp_path, "personal/mine.yaml", "secret-personal-variant\n")
        stdout = json.dumps(
            {
                "result": "done",
                "tool-calls": {"shell": 2, "read": 3},
                "refusals": [{"hook": "guard-shell", "tool": "shell"}],
            }
        )
        output = StandInToolReader().read(stdout, "", 0)
        builder = StepShapingBuilder(tmp_path)
        shapings = [builder.build([pin], [override], [variant], output=output) for override in overrides]

        git_dir = tmp_path / ".git"
        git_dir.mkdir()
        times = iter(datetime(2026, 12, 3, 9, minute, tzinfo=UTC) for minute in (0, 1, 2, 5))
        recorder = JournalRecorder(git_dir, self.TICKET, clock=lambda: next(times))
        recorder.begin(["src/a.py"], self.PLAN)
        for planned, shaping in zip(("K01", "K02"), shapings, strict=True):
            recorder.task_started(planned)
            recorder.task_ended(planned, JournalTaskState.HANDED_OFF, f"pending/{planned}.patch", shaping=shaping)

        journal = recorder.journal()
        assert journal is not None
        steps: List[StepFigures] = []
        for task_id, override in zip(("K01", "K02"), overrides, strict=True):
            task = journal.task(task_id)
            assert task is not None
            assert task.shaping is not None
            assert task.started is not None
            assert task.ended is not None
            (pack,) = task.shaping.inputs_of(ShapingInputKind.WORKFLOW_PACK)
            assert (pack.version, pack.hash) == ("1.2.0", self.PACK_HASH)
            (recorded,) = task.shaping.inputs_of(ShapingInputKind.OVERRIDE)
            assert recorded.hash == self._digest(override)
            (personal,) = task.shaping.inputs_of(ShapingInputKind.PERSONAL_VARIANT)
            assert personal.hash == self._digest(variant)
            assert task.shaping.tool_calls is not None
            assert {entry.key: entry.count for entry in task.shaping.tool_calls} == {"shell": 2, "read": 3}
            assert task.shaping.refusals is not None
            assert [(refusal.hook, refusal.tool) for refusal in task.shaping.refusals] == [
                ("guard-shell", AgentTool.SHELL)
            ]
            telemetry = task.shaping.telemetry()
            assert all(entry.path is None for entry in telemetry.inputs)
            assert "personal/mine.yaml" not in telemetry.model_dump_json()
            steps.append(
                StepFigures.model_validate(
                    {
                        "ticket": self.TICKET,
                        "task": task.id,
                        "shaping": task.shaping,
                        "time-s": int((task.ended - task.started).total_seconds()),
                    }
                )
            )
        assert "secret-" not in recorder.location().read_text(encoding="utf-8")

        comparison = VariantComparison()
        groups = comparison.groups(steps, ShapingInputKind.OVERRIDE)
        report = EfficiencyReportFile(tmp_path)
        report.write("P9", comparison.section(groups))

        text = report.read("P9")
        rows = [line for line in text.splitlines() if line.startswith("| override |")]
        assert len(rows) == 2
        assert [group.time_s for group in groups] == [180, 60]
        assert "secret-" not in text
