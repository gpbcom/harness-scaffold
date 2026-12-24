from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.app.exception import SEAppConfigSectionMissing
from hscaffold.core.config.app.file import AppConfigFile
from tests.e2e.benchmark.catalog.catalog import HeadToHeadCatalog


class TestHeadToHeadCatalog:
    NOBODY_WINS: ClassVar[List[str]] = ["contradictions", "terminology-drift", "corpus-meaning"]
    D46_ITEMS: ClassVar[List[str]] = [
        "approval-gates",
        "one-commit-per-ticket",
        "file-ownership",
        "start-rule",
        "drift-checked-files",
        "spec-ids",
        "ai-tool-reach",
    ]
    LOWER_IS_BETTER: ClassVar[List[str]] = ["tokens", "time-s", "person-minutes", "defects-after-merge"]
    SECTION: ClassVar[Dict[str, JsonValue]] = {
        "samples": ["new", "existing"],
        "steps": ["plan", "build"],
        "measures": ["tokens", "cost-usd"],
        "model-measures": ["tokens"],
        "checks": ["approval-gates"],
        "tracked": ["community", "maturity"],
        "minutes-per-intervention": 2.0,
        "criteria": [
            {
                "id": "approval-gates",
                "title": "Approval gates",
                "measure": "approval-gates",
                "better": "higher",
                "next-step": "Add a probe of the gate",
                "nobody-wins": False,
            },
            {
                "id": "tokens",
                "title": "Tokens",
                "measure": "tokens",
                "better": "lower",
                "next-step": "Send less to the model",
                "nobody-wins": False,
            },
        ],
    }

    def _rows(self, section: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        return cast(List[Dict[str, JsonValue]], section["criteria"])

    def _names(self, section: Dict[str, JsonValue], key: str) -> List[str]:
        return cast(List[str], section[key])

    def _written(self, folder: Path, document: Dict[str, JsonValue]) -> HeadToHeadCatalog:
        path = folder / "app.yaml"
        path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
        return HeadToHeadCatalog(AppConfigFile(path=path))

    def _read_whole(self, folder: Path, section: Dict[str, JsonValue]) -> None:
        catalog = self._written(folder, {"head-to-head": section})
        catalog.model_measures()
        catalog.criteria()

    def test_the_shipped_section_names_a_new_and_an_existing_sample(self) -> None:
        assert HeadToHeadCatalog().samples() == ["new", "existing"]

    def test_the_shipped_section_lists_the_steps_in_order(self) -> None:
        steps = ["install", "set-up", "specify", "plan", "build", "review", "merge"]

        assert HeadToHeadCatalog().steps() == steps

    def test_the_shipped_section_lists_the_six_measures(self) -> None:
        measures = ["tokens", "cost-usd", "time-s", "person-minutes", "defects-after-merge", "ambiguities-found"]

        assert HeadToHeadCatalog().measures() == measures

    def test_every_model_measure_is_a_measure(self) -> None:
        catalog = HeadToHeadCatalog()

        assert catalog.model_measures()
        assert set(catalog.model_measures()) <= set(catalog.measures())

    def test_there_is_one_criterion_per_check_and_per_measure_but_the_cost(self) -> None:
        catalog = HeadToHeadCatalog()
        expected = catalog.checks() + [measure for measure in catalog.measures() if measure != "cost-usd"]

        assert sorted(criterion.measure for criterion in catalog.criteria()) == sorted(expected)

    def test_every_criterion_is_named_after_its_measure(self) -> None:
        criteria = HeadToHeadCatalog().criteria()

        assert criteria
        assert [criterion.id for criterion in criteria] == [criterion.measure for criterion in criteria]

    def test_only_what_nobody_wins_is_marked_so(self) -> None:
        marked = [criterion.id for criterion in HeadToHeadCatalog().criteria() if criterion.nobody_wins]

        assert sorted(marked) == sorted(self.NOBODY_WINS)

    @pytest.mark.parametrize("item", D46_ITEMS)
    def test_each_item_d46_names_is_a_criterion(self, item: str) -> None:
        assert item in [criterion.id for criterion in HeadToHeadCatalog().criteria()]

    @pytest.mark.parametrize("item", ["community", "maturity"])
    def test_community_and_maturity_are_tracked_and_never_scored(self, item: str) -> None:
        catalog = HeadToHeadCatalog()

        assert item in catalog.tracked()
        assert item not in [criterion.id for criterion in catalog.criteria()]

    def test_one_intervention_of_the_person_counts_two_minutes(self) -> None:
        assert HeadToHeadCatalog().minutes_per_intervention() == 2.0

    def test_only_the_costs_of_a_run_are_better_when_lower(self) -> None:
        criteria = HeadToHeadCatalog().criteria()
        lower = [criterion.id for criterion in criteria if criterion.better == "lower"]
        higher = [criterion.id for criterion in criteria if criterion.better == "higher"]

        assert sorted(lower) == sorted(self.LOWER_IS_BETTER)
        assert sorted(higher) == sorted([*HeadToHeadCatalog().checks(), "ambiguities-found"])

    def test_a_written_section_is_read_in_file_order(self, tmp_path: Path) -> None:
        catalog = self._written(tmp_path, {"head-to-head": deepcopy(self.SECTION)})

        assert [criterion.id for criterion in catalog.criteria()] == ["approval-gates", "tokens"]
        assert catalog.criteria()[1].next_step == "Send less to the model"

    def test_a_file_without_the_section_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEAppConfigSectionMissing):
            self._written(tmp_path, {"other": {}}).criteria()

    def test_a_section_without_its_criteria_is_refused(self, tmp_path: Path) -> None:
        section = deepcopy(self.SECTION)
        del section["criteria"]

        with pytest.raises(SEAppConfigSectionMissing):
            self._written(tmp_path, {"head-to-head": section}).criteria()

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            pytest.param("better", "sideways", id="unknown-direction"),
            pytest.param("measure", "no-such-measure", id="unknown-measure"),
        ],
    )
    def test_a_criterion_with_a_bad_value_is_refused_by_its_id(self, tmp_path: Path, key: str, value: str) -> None:
        section = deepcopy(self.SECTION)
        self._rows(section)[0][key] = value

        with pytest.raises(ValueError, match="approval-gates"):
            self._written(tmp_path, {"head-to-head": section}).criteria()

    def test_a_repeated_criterion_id_is_refused(self, tmp_path: Path) -> None:
        section = deepcopy(self.SECTION)
        self._rows(section).append(deepcopy(self._rows(section)[1]))

        with pytest.raises(ValueError, match="tokens"):
            self._written(tmp_path, {"head-to-head": section}).criteria()

    def test_a_tracked_item_cannot_be_a_criterion(self, tmp_path: Path) -> None:
        section = deepcopy(self.SECTION)
        self._names(section, "checks").append("community")
        self._rows(section)[0].update({"id": "community", "measure": "community"})

        with pytest.raises(ValueError, match="community"):
            self._written(tmp_path, {"head-to-head": section}).criteria()

    def test_a_model_measure_that_is_no_measure_is_refused(self, tmp_path: Path) -> None:
        section = deepcopy(self.SECTION)
        self._names(section, "model-measures").append("no-such-measure")

        with pytest.raises(ValueError, match="no-such-measure"):
            self._read_whole(tmp_path, section)
