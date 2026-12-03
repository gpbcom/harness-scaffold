"""A change to a module of ``erp_models`` reaches the areas of the packages that import it (D576, TKT-16)."""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Set

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.layout.model_importer_areas import ModelImporterAreas

MODELS = "backend/models/src/erp_models"
IMPORTERS = (
    "# Generated: never edit by hand.\n"
    "modules:\n"
    "  base/erp_model.py: [erp-context, platform]\n"
    "  ids/company_id.py: [platform]\n"
    "  money/money.py: []\n"
    "  testing/stand_in/stand_in_route.py: [erp-testing, gone]\n"
)


def a_tree(root: Path, importers: str = IMPORTERS) -> Path:
    files = {
        "backend/models/importers.yaml": importers,
        "backend/shared/context/pyproject.toml": "[project]\nname = 'erp-context'\n",
        "backend/shared/testing/pyproject.toml": "[project]\nname = 'erp-testing'\n",
        "backend/platform/pyproject.toml": "[project]\nname = 'platform'\n",
        "backend/platform/Dockerfile": "FROM scratch\n",
    }
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    return root


class TestModelImporterAreas:
    @pytest.mark.parametrize(
        ("files", "areas"),
        [
            ([f"{MODELS}/ids/company_id.py"], {"backend/platform"}),
            ([f"{MODELS}/base/erp_model.py"], {"backend/platform", "backend/shared/context"}),
            ([f"{MODELS}/base/"], {"backend/platform", "backend/shared/context"}),
            ([f"./{MODELS}/testing/stand_in/stand_in_route.py"], {"backend/shared/testing"}),
            ([f"{MODELS}/money/money.py"], set()),
            ([f"{MODELS}/ids/new_id.py"], set()),
            (["backend/platform/src/erp_platform/a.py", "docs/notes.md"], set()),
        ],
        ids=["one-importer", "two-importers", "a-folder", "an-unknown-importer", "no-importer", "new", "no-model"],
    )
    def test_the_areas_of_the_importers_are_reached(self, tmp_path: Path, files: List[str], areas: Set[str]) -> None:
        assert ModelImporterAreas().areas_of(files, a_tree(tmp_path)) == areas

    @pytest.mark.parametrize("importers", ["modules: [not, a, map]\n", "{ not yaml\n"], ids=["shape", "yaml"])
    def test_a_map_that_cannot_be_read_reaches_no_area(self, tmp_path: Path, importers: str) -> None:
        assert ModelImporterAreas().areas_of([f"{MODELS}/ids/company_id.py"], a_tree(tmp_path, importers)) == set()

    def test_a_tree_without_a_map_reaches_no_area(self, tmp_path: Path) -> None:
        assert ModelImporterAreas().areas_of([f"{MODELS}/ids/company_id.py"], tmp_path) == set()

    def test_the_committed_map_names_only_packages_of_the_workspace(self) -> None:
        root = Path(__file__).resolve().parents[3]
        reader = ModelImporterAreas()
        everything = reader.areas_of([f"{MODELS}/"], root)
        named = {name for names in reader.importers(root).values() for name in names}
        assert len(everything) == len(named)
