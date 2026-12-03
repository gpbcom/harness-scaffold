"""The start rule reads the layout D576: model importers lock their areas, derived files lock nothing (TKT-16).

A change to a module of ``erp_models`` reaches every package that imports it (``backend/models/importers.yaml``), so it
locks their areas. ``importers.yaml`` and the graphs of the container folders are written again by ``integrate`` and
``finish``: no plan holds them, so two tickets never wait for each other on them. A service folder of either layout
holds ``uv.lock``.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.tickets.file_lock.helpers import write_plan_with_files
from tests.harness.tickets.helpers import APPROVED, DONE, git, lines, make_repo, open_ticket, run

SALES = "T9.05"
MODELS = "T9.06"
OTHER = "T9.07"
MODULE = "backend/models/src/erp_models/ids/company_id.py"
TICKETS: Dict[str, JsonTypes.Object] = {
    DONE: {"deps": [], "external": [], "area": "docs", "size": "S"},
    SALES: {"deps": [], "external": [], "area": "backend/sales", "size": "S"},
    MODELS: {"deps": [], "external": [], "area": "backend/models", "size": "S"},
    OTHER: {"deps": [], "external": [], "area": "packs/countries", "size": "S"},
}
IMPORTERS = (
    "# The workspace packages that import each module of erp_models. Generated: never edit by hand.\n"
    "modules:\n"
    "  ids/company_id.py: [sales]\n"
    "  money/money.py: []\n"
)


def a_repository(base: Path) -> Path:
    main = make_repo(base)
    (base / "graph.json").write_text(json.dumps({"tickets": TICKETS}), encoding="utf-8")
    files = {
        "backend/models/importers.yaml": IMPORTERS,
        "backend/sales/pyproject.toml": "[project]\nname = 'sales'\n",
        "backend/sales/Dockerfile": "",
        "backend/README.md": "# Back end\n",
        "backend/shared/README.md": "# Shared\n",
    }
    for name, text in files.items():
        (main / name).parent.mkdir(parents=True, exist_ok=True)
        (main / name).write_text(text, encoding="utf-8")
    git(main, "add", "-A")
    git(main, "commit", "-m", "layout")
    return main


class TestTicketsFileLockDerived:
    def test_a_plan_that_changes_a_model_module_locks_the_areas_of_its_importers(self, tmp_path: Path) -> None:
        main = a_repository(tmp_path)
        write_plan_with_files(main, SALES, APPROVED, ["backend/sales/src/erp_sales/x.py"])
        open_ticket(main, SALES)
        write_plan_with_files(main, MODELS, APPROVED, [MODULE])
        result = run(main, "check", "--ticket", MODELS)
        assert result.returncode == 1, result.stdout
        assert any("backend/sales" in line and "(area lock)" in line for line in lines(result)), result.stdout

    @pytest.mark.parametrize(
        "module",
        ["backend/models/src/erp_models/money/money.py", "backend/models/src/erp_models/ids/new_id.py"],
        ids=["imported-by-none", "not-listed-yet"],
    )
    def test_a_model_module_no_package_imports_locks_no_other_area(self, tmp_path: Path, module: str) -> None:
        main = a_repository(tmp_path)
        write_plan_with_files(main, SALES, APPROVED, ["backend/sales/src/erp_sales/x.py"])
        open_ticket(main, SALES)
        write_plan_with_files(main, MODELS, APPROVED, [module])
        result = run(main, "check", "--ticket", MODELS)
        assert result.returncode == 0, result.stdout

    @pytest.mark.parametrize(
        "derived",
        [["backend/models/importers.yaml"], ["backend/.graphify/graph.svg"], ["backend/.graphify/"]],
        ids=["importers", "container-graph", "container-graph-folder"],
    )
    def test_a_derived_file_holds_no_plan(self, tmp_path: Path, derived: List[str]) -> None:
        main = a_repository(tmp_path)
        write_plan_with_files(main, OTHER, APPROVED, ["packs/countries/fr.yaml", *derived])
        open_ticket(main, OTHER)
        write_plan_with_files(main, MODELS, APPROVED, ["backend/models/src/erp_models/money/money.py", *derived])
        result = run(main, "check", "--ticket", MODELS)
        assert result.returncode == 0, result.stdout

    def test_the_graph_of_a_package_still_holds_its_plan(self, tmp_path: Path) -> None:
        main = a_repository(tmp_path)
        (main / "backend/sales/README.md").write_text("# Sales\n", encoding="utf-8")
        graph = "backend/sales/.graphify/graph.svg"
        write_plan_with_files(main, OTHER, APPROVED, ["packs/countries/fr.yaml", graph])
        open_ticket(main, OTHER)
        write_plan_with_files(main, MODELS, APPROVED, ["backend/models/src/erp_models/money/money.py", graph])
        result = run(main, "check", "--ticket", MODELS)
        assert result.returncode == 1
        assert any(graph in line and "(file lock)" in line for line in lines(result)), result.stdout

    def test_a_service_folder_holds_the_uv_lock(self, tmp_path: Path) -> None:
        main = a_repository(tmp_path)
        write_plan_with_files(main, OTHER, APPROVED, ["backend/stock/"])
        open_ticket(main, OTHER)
        write_plan_with_files(main, MODELS, APPROVED, ["uv.lock"])
        result = run(main, "check", "--ticket", MODELS)
        assert result.returncode == 1
        assert any("changes uv.lock" in line and "(file lock)" in line for line in lines(result)), result.stdout
