from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.engine.orchestrator.run.shaping.shaping import StepShaping
from hscaffold.model.module.lifecycle.override.figure.figure import ProposalFigures
from hscaffold.model.module.lifecycle.override.side.side import FigureSide
from tests.module.lifecycle.override.figure.helpers import (
    HASH,
    OTHER_HASH,
    OWN_FILE,
    VARIANT_PATH,
    a_journal,
    a_shaping,
    a_step,
    at,
    the_figures,
)
from tests.module.rule.efficiency.fact.helpers import a_record


class TestOverrideFigures:
    def _project(self, root: Path) -> None:
        a_journal(root, "T1.03", [a_step(4, shaping=a_shaping())])
        a_journal(root, "T1.01", [a_step(0, shaping=a_shaping())])
        a_journal(root, "T1.02", [a_step(2, shaping=a_shaping())])
        a_journal(root, "T1.04", [a_step(1, shaping=a_shaping(OTHER_HASH))])
        a_journal(root, "T1.05", [a_step(3)])

    def test_three_shaped_tickets_are_set_against_the_two_others_of_the_period(self, tmp_path: Path) -> None:
        self._project(tmp_path)

        figures = the_figures(tmp_path).figures(HASH)

        assert figures.measured is True
        assert figures.shaped.count == 3
        assert figures.shaped.tickets == ["T1.01", "T1.02", "T1.03"]
        assert figures.others.count == 2
        assert figures.others.tickets == ["T1.04", "T1.05"]

    @pytest.mark.parametrize("day", [-20, 30])
    def test_a_ticket_outside_the_period_is_left_out(self, tmp_path: Path, day: int) -> None:
        self._project(tmp_path)
        a_journal(tmp_path, "T1.06", [a_step(day)])

        figures = the_figures(tmp_path).figures(HASH)

        assert figures.others.tickets == ["T1.04", "T1.05"]
        assert "T1.06" not in figures.shaped.tickets

    def test_a_hash_no_step_holds_is_not_measured_and_both_sides_are_empty(self, tmp_path: Path) -> None:
        self._project(tmp_path)

        figures = the_figures(tmp_path).figures("sha256:" + "c" * 64)

        assert figures.measured is False
        assert figures.shaped == FigureSide()
        assert figures.others == FigureSide()

    def test_a_project_without_step_records_is_not_measured(self, tmp_path: Path) -> None:
        figures = the_figures(tmp_path)

        assert figures.journals() == []
        assert figures.figures(HASH) == ProposalFigures()

    @pytest.mark.parametrize("kind", ["override", "personal-variant"])
    def test_an_override_and_a_personal_variant_input_both_match(self, tmp_path: Path, kind: str) -> None:
        a_journal(tmp_path, "T1.01", [a_step(0, shaping=a_shaping(kind=kind))])
        figures = the_figures(tmp_path)

        assert figures.shaped_by(figures.journals()[0], HASH) is True
        assert figures.figures(HASH).shaped.tickets == ["T1.01"]

    @pytest.mark.parametrize(
        "shaping",
        [None, a_shaping(OTHER_HASH), a_shaping(kind="workflow-pack")],
        ids=["no-shaping", "other-hash", "other-kind"],
    )
    def test_a_step_without_the_hash_in_a_shaping_kind_does_not_match(
        self, tmp_path: Path, shaping: Optional[StepShaping]
    ) -> None:
        a_journal(tmp_path, "T1.01", [a_step(0, shaping=shaping)])
        figures = the_figures(tmp_path)

        assert figures.shaped_by(figures.journals()[0], HASH) is False
        assert figures.figures(HASH).measured is False

    def test_the_journals_are_sorted_by_ticket(self, tmp_path: Path) -> None:
        self._project(tmp_path)

        journals = the_figures(tmp_path).journals()

        assert [journal.ticket for journal in journals] == ["T1.01", "T1.02", "T1.03", "T1.04", "T1.05"]

    def test_the_period_runs_from_the_earliest_start_to_the_latest_end(self, tmp_path: Path) -> None:
        a_journal(tmp_path, "T1.01", [a_step(0, 60), a_step(5, 120)])
        a_journal(tmp_path, "T1.02", [a_step(2, 30)])
        figures = the_figures(tmp_path)

        assert figures.period(figures.journals()) == (at(0), at(5, 120))

    def test_there_is_no_period_without_any_journal(self, tmp_path: Path) -> None:
        assert the_figures(tmp_path).period([]) is None

    def test_the_time_is_the_sum_of_the_step_durations_in_whole_seconds(self, tmp_path: Path) -> None:
        a_journal(tmp_path, "T1.01", [a_step(0, 90.2, a_shaping()), a_step(1, 30.3)])
        a_journal(tmp_path, "T1.02", [a_step(0, 45, a_shaping()), a_step(1, None)])

        shaped = the_figures(tmp_path).figures(HASH).shaped

        assert shaped.time_s == 165

    def test_figures_nothing_records_stay_unknown(self, tmp_path: Path) -> None:
        self._project(tmp_path)

        figures = the_figures(tmp_path).figures(HASH)

        for side in (figures.shaped, figures.others):
            assert side.tokens is None
            assert side.cost is None
            assert side.rework is None
            assert side.findings is None

    def test_tokens_and_cost_are_the_sums_of_the_known_ticket_figures(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        calls = CallJournal(tmp_path)
        calls.append(a_record(1, ticket="T1.01", tokens={"opus": 7}, cost=0.5))
        calls.append(a_record(2, ticket="T1.03", tokens={"opus": 3, "sonnet": 2}, cost=0.25))

        figures = the_figures(tmp_path).figures(HASH)

        assert figures.shaped.tokens == 12
        assert figures.shaped.cost == pytest.approx(0.75)
        assert figures.others.tokens is None
        assert figures.others.cost is None

    def test_a_side_of_no_journal_is_empty(self, tmp_path: Path) -> None:
        assert the_figures(tmp_path).side([]) == FigureSide()

    def test_an_unreadable_journal_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._project(tmp_path)
        broken = tmp_path / ".git" / "hscaffold" / "T1.02" / "state.json"
        broken.write_text("{not json", encoding="utf-8")

        with caplog.at_level(logging.WARNING):
            figures = the_figures(tmp_path).figures(HASH)

        assert figures.shaped.tickets == ["T1.01", "T1.03"]
        assert "T1.02" not in figures.others.tickets
        assert any(record.levelno == logging.WARNING and "T1.02" in record.getMessage() for record in caplog.records)

    def test_the_figures_hold_ticket_ids_and_numbers_only(self, tmp_path: Path) -> None:
        a_journal(tmp_path, "T1.01", [a_step(0, 60, a_shaping()), a_step(2, 60)])
        a_journal(tmp_path, "T1.02", [a_step(1, 30)])

        figures = the_figures(tmp_path).figures(HASH)
        dumped = figures.model_dump(mode="json")

        unknown = {"tokens": None, "cost": None, "rework": None, "findings": None}
        assert dumped == {
            "shaped": {"tickets": ["T1.01"], "time_s": 120, **unknown},
            "others": {"tickets": ["T1.02"], "time_s": 30, **unknown},
        }
        text = figures.model_dump_json()
        assert OWN_FILE not in text
        assert VARIANT_PATH not in text
        assert HASH not in text
