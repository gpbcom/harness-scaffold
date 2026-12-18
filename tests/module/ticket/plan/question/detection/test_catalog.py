from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.plan.catalog.catalog import PlanQuestionCatalog
from hscaffold.module.ticket.plan.question.detection.detection import PlanQuestionDetection


class TestPlanQuestionCatalogSection:
    def _detection(self, root: Path) -> PlanQuestionDetection:
        return PlanQuestionDetection(root)

    def test_the_shipped_section_loads_as_a_catalogue(self, tmp_path: Path) -> None:
        assert isinstance(self._detection(tmp_path).read_catalog(), PlanQuestionCatalog)

    def test_the_requirements_are_the_four_kinds(self, tmp_path: Path) -> None:
        assert self._detection(tmp_path).read_catalog().requirements == ["BR", "NFR", "REQ", "UC"]

    @pytest.mark.parametrize("path", ["migrations/0001.sql", "src/shop/models/order.py"])
    def test_a_migration_and_a_model_are_storage(self, tmp_path: Path, path: str) -> None:
        detection = self._detection(tmp_path)
        assert detection.matches(path, detection.read_catalog().storage)

    @pytest.mark.parametrize("path", ["Dockerfile", "charts/shop/Chart.yaml", "infra/helm/values.yaml"])
    def test_a_dockerfile_and_a_chart_are_an_image_or_a_chart(self, tmp_path: Path, path: str) -> None:
        detection = self._detection(tmp_path)
        assert detection.matches(path, detection.read_catalog().image)

    @pytest.mark.parametrize("path", ["compose.yaml", "docker-compose.yml"])
    def test_the_two_usual_names_are_a_compose_file(self, tmp_path: Path, path: str) -> None:
        detection = self._detection(tmp_path)
        assert detection.matches(path, detection.read_catalog().compose)

    @pytest.mark.parametrize(
        "path", ["docs/specs/02-functional/f01-shop/data/e-f1-01-order.md", "docs/technical/data/data-model.md"]
    )
    def test_an_entity_page_and_the_data_model_are_data_model_pages(self, tmp_path: Path, path: str) -> None:
        detection = self._detection(tmp_path)
        assert detection.matches(path, detection.read_catalog().data_model)

    @pytest.mark.parametrize("path", ["src/shop/order.py", "README.md"])
    def test_an_ordinary_file_is_none_of_them(self, tmp_path: Path, path: str) -> None:
        detection = self._detection(tmp_path)
        catalog = detection.read_catalog()
        patterns: List[str] = catalog.storage + catalog.image + catalog.compose + catalog.data_model
        assert not detection.matches(path, patterns)
