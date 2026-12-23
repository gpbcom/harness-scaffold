from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Optional, Type

import pytest

from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.model.module.ticket.timing.step.step import AgentStep
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.timing.exception import SETicketTimingUnreadable
from hscaffold.module.ticket.timing.step.step import TicketSteps
from hscaffold.module.ticket.timing.timing import TicketTimings
from tests.extension.adapter.ai.stub_ai_tool import StubAiToolAdapter


class TestTicketSteps:
    @staticmethod
    def a_step(
        call_id: str = "c1",
        provider: Optional[str] = "anthropic",
        model: Optional[str] = "sonnet",
        reasoning: Optional[str] = "high",
        turns: Optional[int] = 12,
    ) -> AgentStep:
        return AgentStep.model_validate(
            {
                "call-id": call_id,
                "task": "K01",
                "agent": "implementer",
                "provider": provider,
                "model": model,
                "reasoning": reasoning,
                "turns": turns,
            }
        )

    @staticmethod
    def a_call(call_id: str = "c1") -> AgentCall:
        return AgentCall.model_validate(
            {
                "call-id": call_id,
                "task": "K06",
                "agent": "test-writer",
                "started": datetime(2026, 1, 1, 10, 0, 0, tzinfo=UTC),
                "ended": datetime(2026, 1, 1, 10, 0, 5, tzinfo=UTC),
                "tokens": {"opus": 100},
            }
        )

    @staticmethod
    def a_request(
        worktree: Path, tier: AgentTier = AgentTier.MID, reasoning: Optional[ReasoningLevel] = None
    ) -> AgentRequest:
        return AgentRequest(
            task_id="K06",
            tier=tier,
            prompt="Do the work.",
            worktree=str(worktree),
            timeout_s=60,
            reasoning=reasoning,
            max_turns=30,
        )

    def test_an_absent_file_has_no_step(self, tmp_path: Path) -> None:
        assert TicketSteps(tmp_path).steps() == []
        assert not (tmp_path / "PROGRESS.md").exists()

    def test_a_file_without_the_section_has_no_step(self, tmp_path: Path) -> None:
        TicketProgressFile(tmp_path).create()
        assert TicketSteps(tmp_path).steps() == []

    def test_a_recorded_step_is_read_back_with_its_values(self, tmp_path: Path) -> None:
        first = self.a_step("c2")
        second = self.a_step("c1", "openai", "a-model", "low", 0)
        assert TicketSteps(tmp_path).record(first) is True
        assert TicketSteps(tmp_path).record(second) is True
        assert TicketSteps(tmp_path).steps() == [first, second]

    def test_a_step_with_every_field_unknown_is_written_not_known_and_read_back_as_none(self, tmp_path: Path) -> None:
        steps = TicketSteps(tmp_path)
        unknown = self.a_step("c1", None, None, None, None)
        steps.record(unknown)
        text = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert "| c1 | K01 | implementer | not known | not known | not known | not known |" in text.splitlines()
        assert steps.steps() == [unknown]

    def test_the_same_call_recorded_twice_returns_false_and_changes_nothing(self, tmp_path: Path) -> None:
        steps = TicketSteps(tmp_path)
        steps.record(self.a_step("c1"))
        before = (tmp_path / "PROGRESS.md").read_bytes()
        assert steps.record(self.a_step("c1", "openai", "a-model", None, 3)) is False
        assert (tmp_path / "PROGRESS.md").read_bytes() == before
        assert steps.steps() == [self.a_step("c1")]

    def test_the_section_has_exactly_the_pinned_format(self, tmp_path: Path) -> None:
        steps = [self.a_step("c2"), self.a_step("c1", "openai", None, None, 0)]
        expected = "\n".join(
            [
                "## Steps",
                "",
                "| Call | Task | Agent | Provider | Model | Reasoning | Turns |",
                "| --- | --- | --- | --- | --- | --- | --- |",
                "| c2 | K01 | implementer | anthropic | sonnet | high | 12 |",
                "| c1 | K01 | implementer | openai | not known | not known | 0 |",
                "",
            ]
        )
        assert TicketSteps(tmp_path).section(steps) == expected

    def test_a_new_file_is_created_with_its_header_and_the_section(self, tmp_path: Path) -> None:
        steps = TicketSteps(tmp_path)
        steps.record(self.a_step())
        text = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert text.startswith("# ")
        assert "Progress of " in text.splitlines()[0]
        assert text.endswith("\n\n" + steps.section([self.a_step()]))

    def test_the_section_is_appended_after_one_blank_line(self, tmp_path: Path) -> None:
        TicketProgressFile(tmp_path).create()
        before = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        steps = TicketSteps(tmp_path)
        steps.record(self.a_step())
        after = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert after == before + "\n" + steps.section([self.a_step()])

    def test_the_other_text_and_the_timings_of_an_existing_file_are_kept(self, tmp_path: Path) -> None:
        progress = TicketProgressFile(tmp_path)
        progress.add_assumptions(["The first assumption."])
        progress.add_event("Started.", datetime(2026, 1, 1, 9, 0, 0, tzinfo=UTC))
        timings = TicketTimings(tmp_path)
        timings.record(self.a_call("c1"))
        calls = timings.calls()
        before = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        steps = TicketSteps(tmp_path)
        steps.record(self.a_step("c1"))
        steps.record(self.a_step("c2"))
        after = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert after.startswith(before)
        assert timings.calls() == calls
        assert progress.assumptions() == ["The first assumption."]
        assert progress.events() == ["Started."]
        assert after.count("## Steps") == 1
        assert len(steps.steps()) == 2

    def test_the_section_is_replaced_in_place_before_a_later_section(self, tmp_path: Path) -> None:
        steps = TicketSteps(tmp_path)
        steps.record(self.a_step("c1"))
        timings = TicketTimings(tmp_path)
        timings.record(self.a_call("c1"))
        later = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        later = later[later.index("## Timings") :]
        assert steps.record(self.a_step("c2")) is True
        text = (tmp_path / "PROGRESS.md").read_text(encoding="utf-8")
        assert text.index("## Steps") < text.index("## Timings")
        assert text.count("## Steps") == 1
        assert text.endswith("\n\n" + later)
        assert [step.call_id for step in steps.steps()] == ["c1", "c2"]

    def test_a_section_heading_written_with_an_icon_is_found(self, tmp_path: Path) -> None:
        steps = TicketSteps(tmp_path)
        steps.record(self.a_step("c1"))
        path = tmp_path / "PROGRESS.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## Steps", "## \U0001f463 Steps"), encoding="utf-8")
        assert [step.call_id for step in steps.steps()] == ["c1"]
        assert steps.record(self.a_step("c2")) is True
        assert path.read_text(encoding="utf-8").count("Steps") == 1
        assert [step.call_id for step in steps.steps()] == ["c1", "c2"]

    @pytest.mark.parametrize(
        "row",
        [
            "| broken |",
            "| c1 | K01 | implementer | anthropic | sonnet | high |",
            "| c1 | K01 | implementer | anthropic | sonnet | high | 12 | more |",
            "| c1 | K01 | implementer | anthropic | sonnet | high | many |",
        ],
    )
    def test_a_malformed_row_is_unreadable(self, tmp_path: Path, row: str, caplog: pytest.LogCaptureFixture) -> None:
        text = "\n".join(
            [
                "# Progress of T0.01",
                "",
                "## Steps",
                "",
                TicketSteps.HEADER,
                TicketSteps.SEPARATOR,
                row,
                "",
            ]
        )
        (tmp_path / "PROGRESS.md").write_text(text, encoding="utf-8")
        with pytest.raises(SETicketTimingUnreadable):
            TicketSteps(tmp_path).steps()
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize(
        ("adapter_class", "provider"),
        [(ClaudeCodeAdapter, "anthropic"), (CodexAdapter, "openai")],
    )
    @pytest.mark.parametrize("reasoning", [None, *ReasoningLevel])
    def test_each_adapter_step_names_its_own_provider_and_model(
        self,
        tmp_path: Path,
        adapter_class: Type[AiToolAdapter],
        provider: str,
        reasoning: Optional[ReasoningLevel],
    ) -> None:
        adapter = adapter_class()
        request = self.a_request(tmp_path, AgentTier.STRONG, reasoning)
        step = TicketSteps(tmp_path).step(self.a_call("c7"), request, adapter, 7)
        assert step.call_id == "c7"
        assert step.task == "K06"
        assert step.agent == "test-writer"
        assert step.provider == provider
        assert step.model == adapter.model_for_tier(AgentTier.STRONG)
        assert step.reasoning == (None if reasoning is None else reasoning.value)
        assert step.turns == 7

    def test_a_run_through_two_adapters_records_one_step_each(self, tmp_path: Path) -> None:
        steps = TicketSteps(tmp_path)
        request = self.a_request(tmp_path, reasoning=ReasoningLevel.MEDIUM)
        first = steps.step(self.a_call("c1"), request, ClaudeCodeAdapter(), 4)
        second = steps.step(self.a_call("c2"), request, CodexAdapter(), None)
        steps.record(first)
        steps.record(second)
        read = TicketSteps(tmp_path).steps()
        assert read == [first, second]
        assert [step.provider for step in read] == ["anthropic", "openai"]
        assert [step.model for step in read] == [
            ClaudeCodeAdapter().model_for_tier(AgentTier.MID),
            CodexAdapter().model_for_tier(AgentTier.MID),
        ]
        assert [step.turns for step in read] == [4, None]

    def test_an_adapter_with_no_catalogue_gives_no_provider(self, tmp_path: Path) -> None:
        step = TicketSteps(tmp_path).step(self.a_call(), self.a_request(tmp_path), StubAiToolAdapter(), 1)
        assert step.provider is None
        assert step.model == "mid-model"

    def test_an_adapter_with_no_model_for_the_tier_gives_no_model(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = StubAiToolAdapter(tier_models={})
        step = TicketSteps(tmp_path).step(self.a_call(), self.a_request(tmp_path), adapter, None)
        assert step.provider is None
        assert step.model is None
        assert step.turns is None
        assert any(
            record.levelno == logging.WARNING and "SEAdapterTierUnknown" in record.getMessage()
            for record in caplog.records
        )

    def test_an_adapter_whose_catalogue_cannot_be_read_gives_no_provider_and_no_model(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        monkeypatch.setattr(ClaudeCodeAdapter, "CATALOG_FOLDER", tmp_path / "no-catalogue")
        request = self.a_request(tmp_path, reasoning=ReasoningLevel.LOW)
        step = TicketSteps(tmp_path).step(self.a_call(), request, ClaudeCodeAdapter(), 2)
        assert step.provider is None
        assert step.model is None
        assert step.reasoning == "low"
        assert step.turns == 2
        assert any(
            record.levelno == logging.WARNING and "SECatalogMissing" in record.getMessage() for record in caplog.records
        )

    def test_the_class_pins_its_constants(self) -> None:
        assert TicketSteps.FILE_NAME == "PROGRESS.md"
        assert TicketSteps.HEADING == "## Steps"
        assert TicketSteps.NOT_KNOWN == "not known"
        assert TicketSteps.HEADER == "| Call | Task | Agent | Provider | Model | Reasoning | Turns |"
        assert TicketSteps.SEPARATOR == "| --- | --- | --- | --- | --- | --- | --- |"
        assert TicketSteps.CELLS == 7
