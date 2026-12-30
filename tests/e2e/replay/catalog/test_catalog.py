from __future__ import annotations

from copy import deepcopy
from operator import methodcaller
from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.app.exception import SEAppConfigSectionMissing
from hscaffold.core.config.app.file import AppConfigFile
from tests.e2e.replay.catalog.catalog import ReplayCatalog


class TestReplayCatalog:
    MEASURES: ClassVar[List[str]] = ["done-passed", "tokens", "cost-usd", "time-s", "rework-rounds", "review-findings"]
    BETTER: ClassVar[Dict[str, str]] = {
        "done-passed": "higher",
        "tokens": "lower",
        "cost-usd": "lower",
        "time-s": "lower",
        "rework-rounds": "lower",
        "review-findings": "lower",
    }
    SECTION: ClassVar[Dict[str, JsonValue]] = {
        "tickets": ["second", "first"],
        "changes": ["agent-pack"],
        "additions": ["max-agents"],
        "measures": ["tokens", "done-passed"],
        "model-measures": ["tokens"],
        "flag-measures": ["done-passed"],
        "better": {"tokens": "lower", "done-passed": "higher"},
        "runs": 3,
        "baseline-tier": "fast",
        "finding-cost-max-usd": 0.5,
    }

    def _section(self, key: str, value: JsonValue) -> Dict[str, JsonValue]:
        section = deepcopy(self.SECTION)
        section[key] = value
        return section

    def _written(self, folder: Path, document: Dict[str, JsonValue]) -> ReplayCatalog:
        path = folder / "app.yaml"
        path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
        return ReplayCatalog(AppConfigFile(path=path))

    def _refused(self, folder: Path, method: str, key: str, value: JsonValue) -> None:
        catalog = self._written(folder, {"replay": self._section(key, value)})

        with pytest.raises(ValueError, match="Invalid "):
            methodcaller(method)(catalog)

    def test_the_class_names_its_section_its_directions_and_the_fewest_runs(self) -> None:
        assert ReplayCatalog.SECTION == "replay"
        assert ReplayCatalog.BETTER == ("higher", "lower")
        assert ReplayCatalog.RUNS_MIN == 2

    @pytest.mark.parametrize(
        ("method", "expected"),
        [
            pytest.param("tickets", ["reading", "archive", "monthly"], id="tickets"),
            pytest.param("changes", ["workflow-pack", "agent-pack", "brief-template", "catalog-tier"], id="changes"),
            pytest.param("additions", ["review-lens", "max-agents"], id="additions"),
            pytest.param("measures", MEASURES, id="measures"),
            pytest.param("model_measures", MEASURES, id="model-measures"),
            pytest.param("flag_measures", ["done-passed", "review-findings"], id="flag-measures"),
            pytest.param("better", BETTER, id="better"),
            pytest.param("runs", 2, id="runs"),
            pytest.param("baseline_tier", "strong", id="baseline-tier"),
            pytest.param("finding_cost_max_usd", 1.0, id="finding-cost-max-usd"),
        ],
    )
    def test_the_shipped_section_holds_the_agreed_value(self, method: str, expected: JsonValue) -> None:
        assert methodcaller(method)(ReplayCatalog()) == expected

    @pytest.mark.parametrize("method", ["model_measures", "flag_measures"])
    def test_every_shipped_model_and_flag_measure_is_a_measure(self, method: str) -> None:
        catalog = ReplayCatalog()
        names = cast(List[str], methodcaller(method)(catalog))

        assert names
        assert set(names) <= set(catalog.measures())

    def test_every_shipped_measure_has_a_direction(self) -> None:
        catalog = ReplayCatalog()

        assert catalog.measures()
        assert set(catalog.measures()) <= set(catalog.better())
        assert set(catalog.better().values()) <= set(ReplayCatalog.BETTER)

    @pytest.mark.parametrize(
        ("method", "key"),
        [
            pytest.param("tickets", "tickets", id="tickets"),
            pytest.param("changes", "changes", id="changes"),
            pytest.param("additions", "additions", id="additions"),
            pytest.param("measures", "measures", id="measures"),
            pytest.param("model_measures", "model-measures", id="model-measures"),
            pytest.param("flag_measures", "flag-measures", id="flag-measures"),
            pytest.param("baseline_tier", "baseline-tier", id="baseline-tier"),
        ],
    )
    def test_a_written_section_is_read_as_written(self, tmp_path: Path, method: str, key: str) -> None:
        catalog = self._written(tmp_path, {"replay": deepcopy(self.SECTION)})

        assert methodcaller(method)(catalog) == self.SECTION[key]

    def test_a_written_direction_number_of_runs_and_cost_are_read_as_written(self, tmp_path: Path) -> None:
        catalog = self._written(tmp_path, {"replay": deepcopy(self.SECTION)})

        assert catalog.better() == {"tokens": "lower", "done-passed": "higher"}
        assert catalog.runs() == 3
        assert catalog.finding_cost_max_usd() == 0.5

    @pytest.mark.parametrize("value", [0, 0.0, 2])
    def test_a_cost_of_zero_or_a_whole_number_is_given_as_a_float(self, tmp_path: Path, value: float) -> None:
        catalog = self._written(tmp_path, {"replay": self._section("finding-cost-max-usd", value)})
        cost = catalog.finding_cost_max_usd()

        assert isinstance(cost, float)
        assert cost == value

    def test_a_file_without_the_section_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEAppConfigSectionMissing):
            self._written(tmp_path, {"other": {}}).tickets()

    @pytest.mark.parametrize(
        ("method", "key"),
        [
            pytest.param("tickets", "tickets", id="tickets"),
            pytest.param("changes", "changes", id="changes"),
            pytest.param("additions", "additions", id="additions"),
            pytest.param("measures", "measures", id="measures"),
            pytest.param("model_measures", "model-measures", id="model-measures"),
            pytest.param("flag_measures", "flag-measures", id="flag-measures"),
        ],
    )
    def test_a_list_key_that_holds_no_list_is_refused(self, tmp_path: Path, method: str, key: str) -> None:
        catalog = self._written(tmp_path, {"replay": self._section(key, "tokens")})

        with pytest.raises(ValueError, match=f"Invalid {key}: 'tokens'. Must be a list."):
            methodcaller(method)(catalog)

    @pytest.mark.parametrize(
        ("method", "key"),
        [
            pytest.param("model_measures", "model-measures", id="model-measure"),
            pytest.param("flag_measures", "flag-measures", id="flag-measure"),
        ],
    )
    def test_an_unknown_model_or_flag_measure_is_refused(self, tmp_path: Path, method: str, key: str) -> None:
        self._refused(tmp_path, method, key, ["tokens", "no-such-measure"])

    @pytest.mark.parametrize(
        "value",
        [
            pytest.param({"tokens": "sideways", "done-passed": "higher"}, id="unknown-direction"),
            pytest.param({"tokens": "lower"}, id="measure-with-no-direction"),
            pytest.param(["tokens", "done-passed"], id="no-mapping"),
        ],
    )
    def test_a_bad_direction_is_refused(self, tmp_path: Path, value: JsonValue) -> None:
        self._refused(tmp_path, "better", "better", value)

    @pytest.mark.parametrize(
        "value",
        [
            pytest.param(True, id="bool"),
            pytest.param("3", id="text"),
            pytest.param(2.5, id="not-whole"),
            pytest.param(1, id="below-the-fewest"),
        ],
    )
    def test_a_bad_number_of_runs_is_refused(self, tmp_path: Path, value: JsonValue) -> None:
        self._refused(tmp_path, "runs", "runs", value)

    @pytest.mark.parametrize(
        "value",
        [
            pytest.param(True, id="bool"),
            pytest.param("1.0", id="text"),
            pytest.param(None, id="nothing"),
            pytest.param(-0.01, id="negative"),
        ],
    )
    def test_a_bad_cost_per_finding_is_refused(self, tmp_path: Path, value: JsonValue) -> None:
        self._refused(tmp_path, "finding_cost_max_usd", "finding-cost-max-usd", value)
