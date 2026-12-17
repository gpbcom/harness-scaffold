from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.done.enums import DoneStatus
from hscaffold.model.module.ticket.done.step.step import DoneStep
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile
from hscaffold.module.ticket.done.check.gate.gate import DoneGate
from hscaffold.module.ticket.exception import SETicketToolMissing
from tests.module.ticket.done.check.gate.helpers import (
    a_gate,
    a_missing_step,
    a_slot,
    a_step,
    a_tree,
    names_of,
)


class TestDoneGate:
    def test_the_defaults_are_the_documented_ones(self) -> None:
        assert DoneGate.TIMEOUT_S == 1800
        assert DoneGate.INSTALL == "install"

    def test_the_verdicts_are_empty_until_the_gate_runs(self, tmp_path: Path) -> None:
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("lint", "pass")])
        assert gate.verdicts == []

    def test_exit_code_zero_passes_and_its_evidence_holds_the_output(self, tmp_path: Path) -> None:
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("lint", "print('hello gate')")])
        asyncio.run(gate.execute())
        verdict = gate.verdicts[0]
        assert verdict.status == DoneStatus.PASSED
        assert verdict.name == "python-lint"
        assert verdict.evidence is not None
        evidence = EvidenceFile(tmp_path / "evidence").path(verdict.evidence)
        assert "hello gate" in evidence.read_text(encoding="utf-8")

    def test_exit_code_three_fails_with_that_exit_code(self, tmp_path: Path) -> None:
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("test", "import sys; sys.exit(3)")])
        asyncio.run(gate.execute())
        assert gate.verdicts[0].status == DoneStatus.FAILED
        assert gate.verdicts[0].exit_code == 3

    @pytest.mark.parametrize(
        ("code", "status"),
        [
            ("print('error')", DoneStatus.PASSED),
            ("import sys; print('all good'); sys.exit(1)", DoneStatus.FAILED),
        ],
    )
    def test_the_verdict_follows_the_exit_code_only(self, tmp_path: Path, code: str, status: DoneStatus) -> None:
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("lint", code)])
        asyncio.run(gate.execute())
        assert gate.verdicts[0].status == status

    def test_a_failed_step_reports_the_file_and_line_it_printed(self, tmp_path: Path) -> None:
        code = "import sys; print('src/a.py:1:8: F401 unused'); sys.exit(1)"
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("lint", code)])
        asyncio.run(gate.execute())
        failure = gate.verdicts[0].failures[0]
        assert failure.file is not None
        assert failure.file.endswith("src/a.py")
        assert failure.line == 1

    def test_the_steps_after_a_failed_one_still_run_in_order(self, tmp_path: Path) -> None:
        steps: List[DoneStep] = [
            a_step("lint", "import sys; sys.exit(1)"),
            a_step("types", "pass"),
            a_step("test", "pass"),
        ]
        gate = a_gate(tmp_path, a_tree(tmp_path), steps)
        asyncio.run(gate.execute())
        assert names_of(gate) == ["python-lint", "python-types", "python-test"]
        assert [verdict.status for verdict in gate.verdicts] == [
            DoneStatus.FAILED,
            DoneStatus.PASSED,
            DoneStatus.PASSED,
        ]

    def test_a_missing_program_names_every_one_and_runs_nothing(self, tmp_path: Path) -> None:
        tree = a_tree(tmp_path)
        marker = tmp_path / "marker.txt"
        steps = [
            a_step("lint", f"open({str(marker)!r}, 'w').close()"),
            a_missing_step("types", "no-such-tool-alpha"),
            a_missing_step("test", "no-such-tool-beta"),
        ]
        gate = a_gate(tmp_path, tree, steps)
        with pytest.raises(SETicketToolMissing) as raised:
            asyncio.run(gate.execute())
        assert "no-such-tool-alpha" in str(raised.value)
        assert "no-such-tool-beta" in str(raised.value)
        assert not marker.exists()
        assert not (tmp_path / "evidence").exists() or list((tmp_path / "evidence").iterdir()) == []

    def test_a_step_whose_folder_is_not_in_the_tree_is_not_applicable(self, tmp_path: Path) -> None:
        step = a_missing_step("lint", "no-such-tool-gamma", folder="absent")
        gate = a_gate(tmp_path, a_tree(tmp_path), [step])
        asyncio.run(gate.execute())
        assert gate.verdicts[0].status == DoneStatus.NOT_APPLICABLE
        assert gate.verdicts[0].reason != ""

    def test_a_failed_install_makes_the_other_steps_of_its_pack_not_applicable(self, tmp_path: Path) -> None:
        steps = [
            a_step("install", "import sys; sys.exit(1)", pack="python"),
            a_step("lint", "pass", pack="python"),
            a_step("lint", "pass", pack="node"),
        ]
        gate = a_gate(tmp_path, a_tree(tmp_path), steps)
        asyncio.run(gate.execute())
        by_name = {verdict.name: verdict for verdict in gate.verdicts}
        assert by_name["python-install"].status == DoneStatus.FAILED
        assert by_name["python-lint"].status == DoneStatus.NOT_APPLICABLE
        assert "install" in by_name["python-lint"].reason
        assert by_name["node-lint"].status == DoneStatus.PASSED

    def test_a_command_past_its_timeout_fails_with_the_time_and_evidence(self, tmp_path: Path) -> None:
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("test", "import time; time.sleep(30)")], timeout_s=1)
        asyncio.run(gate.execute())
        verdict = gate.verdicts[0]
        assert verdict.status == DoneStatus.FAILED
        assert verdict.exit_code is None
        assert "1" in verdict.reason
        assert verdict.evidence is not None
        assert EvidenceFile(tmp_path / "evidence").path(verdict.evidence).exists()

    def test_a_heavy_step_holds_a_slot_until_the_gate_closes(self, tmp_path: Path) -> None:
        slot = a_slot(tmp_path)
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("test", "pass", heavy=True)], slot=slot)

        async def scenario() -> List[bool]:
            await gate.initialize()
            during = slot.held
            await gate.run()
            running = slot.held
            await gate.close()
            return [during, running, slot.held]

        assert asyncio.run(scenario()) == [True, True, False]

    def test_no_slot_is_held_after_a_failure(self, tmp_path: Path) -> None:
        slot = a_slot(tmp_path)
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("test", "import sys; sys.exit(2)", heavy=True)], slot=slot)
        asyncio.run(gate.execute())
        assert not slot.held

    def test_no_slot_is_held_after_a_missing_tool(self, tmp_path: Path) -> None:
        slot = a_slot(tmp_path)
        steps = [a_step("test", "pass", heavy=True), a_missing_step("lint", "no-such-tool-delta")]
        gate = a_gate(tmp_path, a_tree(tmp_path), steps, slot=slot)
        with pytest.raises(SETicketToolMissing):
            asyncio.run(gate.execute())
        assert not slot.held

    def test_light_steps_take_no_slot(self, tmp_path: Path) -> None:
        slot = a_slot(tmp_path)
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("lint", "pass")], slot=slot)

        async def scenario() -> bool:
            await gate.initialize()
            held = slot.held
            await gate.close()
            return held

        assert asyncio.run(scenario()) is False

    def test_a_tool_reporting_line_zero_still_gives_a_failed_verdict_and_the_next_step_runs(
        self, tmp_path: Path
    ) -> None:
        code = "import sys; print('src/a.py:0: Parsing error'); sys.exit(1)"
        steps = [a_step("lint", code), a_step("test", "pass")]
        gate = a_gate(tmp_path, a_tree(tmp_path), steps)
        asyncio.run(gate.execute())
        assert [verdict.status for verdict in gate.verdicts] == [DoneStatus.FAILED, DoneStatus.PASSED]
        failures = gate.verdicts[0].failures
        assert [(failure.file, failure.line) for failure in failures] == [("src/a.py", None)]

    def test_a_secret_a_failing_tool_prints_is_in_no_failure_and_not_in_the_evidence(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("DEMO_TOKEN", "s3cr3t-value-123")
        code = "import sys; print('leaked s3cr3t-value-123'); sys.exit(1)"
        gate = a_gate(tmp_path, a_tree(tmp_path), [a_step("lint", code)])
        asyncio.run(gate.execute())
        verdict = gate.verdicts[0]
        assert verdict.evidence is not None
        evidence = EvidenceFile(tmp_path / "evidence").path(verdict.evidence).read_text(encoding="utf-8")
        assert "s3cr3t-value-123" not in evidence
        assert all("s3cr3t-value-123" not in failure.message for failure in verdict.failures)
