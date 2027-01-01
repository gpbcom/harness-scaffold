from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path
from typing import List

import pytest

from hscaffold.engine.brief.report.report import UntrustedReport
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.module.rule.efficiency.exception import (
    SEEfficiencyPhaseInvalidError,
    SEEfficiencyPhaseUnknownError,
)
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.rule.exception import SERuleConfigRefusedError
from tests.module.rule.efficiency.fact.helpers import (
    a_call,
    a_done,
    a_roadmap,
    a_ticket_folder,
    with_timings,
)

HARNESS_ON_MAIN = (
    "project:\n"
    "  name: demo\n"
    "  description: A demo project.\n"
    "languages:\n"
    "- python\n"
    "git:\n"
    "  host: github\n"
    "  main-branch: main\n"
    "  development-branch: trunk\n"
    "project-management:\n"
    "  tool: jira\n"
    "  site: https://example.atlassian.net\n"
    "  project: DEMO\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
    "modules:\n"
    "  tickets: true\n"
    "  specs: true\n"
    "  board: true\n"
    "  rules: true\n"
    "  qa: false\n"
)


class TestPhaseFactsReader:
    TICKETS = ["T5.10", "T5.02", "T5.01", "T4.01"]

    def _reader(self, root: Path, merged: List[str]) -> PhaseFactsReader:
        a_roadmap(root, self.TICKETS)
        return PhaseFactsReader(root, done=a_done(root, merged))

    def _read(self, reader: PhaseFactsReader, phase: str = "P5") -> PhaseFacts:
        return asyncio.run(reader.read(phase))

    def test_the_phase_text_is_stripped(self, tmp_path: Path) -> None:
        assert self._reader(tmp_path, []).phase(" P5 ") == "P5"

    @pytest.mark.parametrize("text", ["5", "Px", "", "P", "P5.1", "p5"])
    def test_a_phase_text_that_is_no_phase_is_refused(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SEEfficiencyPhaseInvalidError):
            self._reader(tmp_path, []).phase(text)

    def test_the_tickets_of_a_phase_are_listed_in_number_order(self, tmp_path: Path) -> None:
        assert self._reader(tmp_path, []).ticket_ids("P5") == ["T5.01", "T5.02", "T5.10"]

    def test_a_phase_without_tickets_is_unknown(self, tmp_path: Path) -> None:
        with pytest.raises(SEEfficiencyPhaseUnknownError):
            self._reader(tmp_path, []).ticket_ids("P9")

    def test_a_ticket_gives_its_calls_agent_time_tokens_and_events(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [])
        calls = [
            a_call("c1", seconds=60, tokens={"opus": 10}),
            a_call("c2", seconds=30, tokens={"opus": 5, "haiku": 2}, offset_s=100),
        ]
        with_timings(tmp_path, "T5.01", calls, ["Task K01 integrated."])

        facts = reader.ticket("T5.01", True)

        assert facts.ticket == "T5.01"
        assert facts.done is True
        assert facts.calls == 2
        assert facts.agent_time_s == 90
        assert facts.model_dump()["tokens"] == {"implementer": {"haiku": 2, "opus": 15}}
        assert facts.events == ["Task K01 integrated."]
        assert facts.pull_request_open_s is None

    def test_the_agent_time_adds_up_every_agent(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [])
        calls = [a_call("c1", "implementer", 60, {"opus": 1}), a_call("c2", "reviewer", 40, {"opus": 1}, 100)]
        with_timings(tmp_path, "T5.01", calls)

        assert reader.ticket("T5.01", False).agent_time_s == 100

    def test_a_ticket_with_a_call_of_unknown_tokens_has_no_tokens(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [])
        with_timings(tmp_path, "T5.01", [a_call("c1", tokens={"opus": 1}), a_call("c2", tokens=None, offset_s=100)])

        facts = reader.ticket("T5.01", False)

        assert facts.calls == 2
        assert facts.agent_time_s == 120
        assert facts.tokens is None

    def test_a_ticket_folder_without_timings_is_not_known(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [])
        a_ticket_folder(tmp_path, "T5.02")

        facts = reader.ticket("T5.02", False)

        assert (facts.calls, facts.agent_time_s, facts.tokens, facts.events) == (0, None, None, [])

    def test_a_missing_ticket_folder_is_not_known(self, tmp_path: Path) -> None:
        facts = self._reader(tmp_path, []).ticket("T5.10", False)

        assert (facts.calls, facts.agent_time_s, facts.tokens, facts.events) == (0, None, None, [])
        assert facts.pull_request_open_s is None

    def test_the_untrusted_runs_of_a_ticket_count_its_untrusted_events_only(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [])
        report = UntrustedReport()
        events = [report.event("K01", 1), "Task K01 integrated.", report.event("K02", 3)]
        with_timings(tmp_path, "T5.01", [a_call("c1", tokens={"opus": 1})], events)

        facts = reader.ticket("T5.01", False)

        assert facts.untrusted_runs == 2
        assert facts.events == events

    def test_a_ticket_without_an_untrusted_event_has_no_untrusted_run(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, [])
        with_timings(tmp_path, "T5.01", [a_call("c1", tokens={"opus": 1})], ["Task K01 integrated."])

        assert reader.ticket("T5.01", False).untrusted_runs == 0
        assert reader.ticket("T5.10", False).untrusted_runs == 0

    def test_read_gives_the_tickets_of_the_phase_with_their_done_state(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, ["T5.01", "T4.01"])
        with_timings(tmp_path, "T5.01", [a_call("c1", tokens={"opus": 1})])

        facts = self._read(reader, " P5 ")

        assert facts.phase == "P5"
        assert [item.ticket for item in facts.tickets] == ["T5.01", "T5.02", "T5.10"]
        assert [item.done for item in facts.tickets] == [True, False, False]
        assert facts.tickets[0].calls == 1
        assert facts.tickets[1].agent_time_s is None

    def test_no_git_host_is_available_and_no_pull_request_time_is_known(self, tmp_path: Path) -> None:
        facts = self._read(self._reader(tmp_path, ["T5.01"]))

        assert facts.host_available is False
        assert all(item.pull_request_open_s is None for item in facts.tickets)

    def test_two_reads_of_the_same_repository_are_equal(self, tmp_path: Path) -> None:
        reader = self._reader(tmp_path, ["T5.01"])
        with_timings(tmp_path, "T5.01", [a_call("c1", tokens={"opus": 1})], ["Task K01 integrated."])

        assert self._read(reader) == self._read(reader)

    def test_read_refuses_a_text_that_is_no_phase(self, tmp_path: Path) -> None:
        with pytest.raises(SEEfficiencyPhaseInvalidError):
            self._read(self._reader(tmp_path, []), "5")

    def test_read_refuses_a_phase_without_tickets(self, tmp_path: Path) -> None:
        with pytest.raises(SEEfficiencyPhaseUnknownError):
            self._read(self._reader(tmp_path, []), "P9")

    def test_a_ticket_merged_on_the_configured_development_branch_reads_as_done(self, tmp_path: Path) -> None:
        a_roadmap(tmp_path, self.TICKETS)
        (tmp_path / "harness.yaml").write_text(HARNESS_ON_MAIN, encoding="utf-8")
        for arguments in (
            ["init", "-q", "-b", "trunk"],
            ["config", "user.email", "test@example.com"],
            ["config", "user.name", "Test"],
            ["commit", "-q", "--allow-empty", "-m", "T5.01: sample"],
        ):
            subprocess.run(["git", *arguments], cwd=tmp_path, check=True, capture_output=True)

        facts = self._read(PhaseFactsReader(tmp_path))

        assert [item.done for item in facts.tickets] == [True, False, False]

    def test_a_reader_without_a_usable_harness_file_is_refused(self, tmp_path: Path) -> None:
        a_roadmap(tmp_path, self.TICKETS)
        with pytest.raises(SERuleConfigRefusedError):
            self._read(PhaseFactsReader(tmp_path))
