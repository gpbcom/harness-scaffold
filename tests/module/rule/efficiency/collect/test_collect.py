from __future__ import annotations

# Standard library imports
import asyncio
import json
import time
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.module.rule.efficiency.collect.collect import EfficiencyCollection
from hscaffold.module.rule.efficiency.exception import SEEfficiencyPhaseInvalidError, SEEfficiencyPhaseUnknownError
from tests.module.rule.efficiency.collect.helpers import SampleProject


class TestEfficiencyCollection:
    TIME_LIMIT_S: ClassVar[float] = 300.0

    def _expected(self, project: SampleProject, untimed: List[str]) -> List[str]:
        lines = [f"Phase P9: {project.TICKET_COUNT} tickets, {project.DONE_COUNT} done."]
        calls = project.CALL_COUNT
        time_s = calls * project.CALL_DURATION_S
        tokens = calls * sum(project.TOKENS.values())
        for ticket in project.ids():
            if ticket in untimed:
                figures = "0 calls, agent time not known, tokens not known"
            else:
                figures = f"{calls} calls, agent time {time_s} s, tokens {tokens}"
            queue = "approval to first build run not known"
            lines.append(f"{ticket}: {figures}, 2 events, pull request not known s, {queue}.")
        lines.append("Runs that reported untrusted content asking for an action: 0.")
        lines.append("Pull-request figures: not known, no Git host adapter.")
        return lines

    def test_the_constants_are_the_pinned_texts(self) -> None:
        assert EfficiencyCollection.NOT_KNOWN == "not known"
        assert EfficiencyCollection.PHASE_LINE == "Phase {phase}: {count} tickets, {done} done."
        assert EfficiencyCollection.TICKET_LINE == (
            "{ticket}: {calls} calls, agent time {time} s, tokens {tokens}, {events} events, pull request {pull} s."
        )
        assert EfficiencyCollection.HOST_LINE == "Pull-request figures: not known, no Git host adapter."
        assert EfficiencyCollection.UNTRUSTED_LINE == (
            "Runs that reported untrusted content asking for an action: {count}."
        )

    def test_the_lines_are_the_phase_the_tickets_in_order_and_the_pull_request_line(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()
        facts = asyncio.run(project.reader().read("P9"))

        assert project.collection().lines(facts) == self._expected(project, [])

    def test_a_ticket_without_timings_reads_not_known(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build(untimed=["T9.02"])
        facts = asyncio.run(project.reader().read("P9"))

        lines = project.collection().lines(facts)

        assert lines == self._expected(project, ["T9.02"])
        assert (
            "T9.02: 0 calls, agent time not known, tokens not known, 2 events, pull request not known s, "
            "approval to first build run not known."
        ) in lines

    @pytest.mark.parametrize("host_available", [True, False])
    def test_the_untrusted_runs_of_the_tickets_are_added_up_after_the_ticket_lines(
        self, tmp_path: Path, host_available: bool
    ) -> None:
        collection = SampleProject(tmp_path).build().collection()
        facts = PhaseFacts.model_validate(
            {
                "phase": "P9",
                "tickets": [
                    {"ticket": "T9.01", "done": True, "untrusted-runs": 2},
                    {"ticket": "T9.02", "done": False},
                    {"ticket": "T9.03", "done": False, "untrusted-runs": 3},
                ],
                "host-available": host_available,
            }
        )

        lines = collection.lines(facts)

        expected = [collection.ticket_line(ticket) for ticket in facts.tickets]
        expected.append("Runs that reported untrusted content asking for an action: 5.")
        if not host_available:
            expected.append(EfficiencyCollection.HOST_LINE)
        assert lines[1:] == expected

    def test_the_lines_are_the_same_twice(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()
        facts = asyncio.run(project.reader().read("P9"))
        collection = project.collection()

        assert collection.lines(facts) == collection.lines(facts)

    def test_the_document_is_the_facts_json_and_is_the_same_twice(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()
        facts = asyncio.run(project.reader().read("P9"))
        collection = project.collection()

        document = collection.document(facts)

        assert document == facts.model_dump_json(indent=2)
        assert document == collection.document(facts)
        assert json.loads(document)

    def test_collecting_as_json_prints_only_the_json_and_returns_success(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()
        facts = asyncio.run(project.reader().read("P9"))
        collection = project.collection()

        code = asyncio.run(collection.collect("P9", as_json=True))

        assert code == ExitCode.SUCCESS
        assert json.loads(project.output()) == json.loads(collection.document(facts))

    def test_collecting_as_json_twice_prints_the_same_text(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()
        collection = project.collection()
        asyncio.run(collection.collect("P9", as_json=True))
        first = project.output()
        project.stream.seek(0)
        project.stream.truncate()

        asyncio.run(collection.collect("P9", as_json=True))

        assert project.output() == first

    def test_collecting_as_json_writes_no_file_and_never_ends_the_phase(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()
        before = project.tree()

        asyncio.run(project.collection().collect("P9", as_json=True))

        assert project.tree() == before
        assert project.phase_end.phases == []

    def test_collecting_without_json_prints_the_lines_and_returns_the_code_of_the_phase_end(
        self, tmp_path: Path
    ) -> None:
        project = SampleProject(tmp_path).build()

        code = asyncio.run(project.collection().collect("P9", as_json=False))

        assert code == SampleProject.END_CODE
        assert project.output().splitlines() == self._expected(project, [])
        assert project.phase_end.phases == ["P9"]

    def test_collecting_30_tickets_as_json_takes_under_300_seconds(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()
        collection = project.collection()

        started = time.perf_counter()
        asyncio.run(collection.collect("P9", as_json=True))

        assert time.perf_counter() - started < self.TIME_LIMIT_S

    @pytest.mark.parametrize("as_json", [True, False])
    @pytest.mark.parametrize("phase", ["", "5", "Px", "P", "9"])
    def test_a_bad_phase_is_refused(self, tmp_path: Path, phase: str, as_json: bool) -> None:
        project = SampleProject(tmp_path).build()

        with pytest.raises(SEEfficiencyPhaseInvalidError):
            asyncio.run(project.collection().collect(phase, as_json=as_json))

        assert project.output() == ""
        assert project.phase_end.phases == []

    def test_a_phase_without_tickets_is_refused(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()

        with pytest.raises(SEEfficiencyPhaseUnknownError):
            asyncio.run(project.collection().collect("P8", as_json=False))

        assert project.phase_end.phases == []
