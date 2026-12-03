"""The harness finds the services of ``backend/<service>`` and reads no old layout (D576, T1.44)."""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional, Set

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.layout.backend_layout import BackendLayout
from bootstrap_harness.reports.gantt.areas.area_resolver import AreaResolver
from bootstrap_harness.reports.gantt.pilots.pilot_finder import PilotFinder

TREE: Dict[str, str] = {
    "backend/models/pyproject.toml": "[project]\nname = 'erp-models'\n",
    "backend/models/Dockerfile": "FROM scratch\n",
    "backend/shared/context/pyproject.toml": "[project]\nname = 'erp_context'\n",
    "backend/services/devops/pyproject.toml": "[project]\nname = 'devops'\n",
    "backend/services/devops/Dockerfile": "FROM scratch\n",
    "backend/platform/pyproject.toml": "[project]\nname = 'platform'\n",
    "backend/platform/Dockerfile": "FROM scratch\n",
    "backend/notes/README.md": "# Not a service: no Dockerfile\n",
    "backend/_template/Dockerfile": "FROM scratch\n",
    "backend/.graphify/Dockerfile": "FROM scratch\n",
    "sdk/pyproject.toml": "[project]\nname = 'erp-sdk'\n",
}


def a_tree(root: Path) -> Path:
    for name, text in TREE.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    return root


class TestBackendLayout:
    def test_the_services_of_the_layout_are_found_and_nothing_else(self, tmp_path: Path) -> None:
        assert BackendLayout(a_tree(tmp_path)).service_folders() == ["backend/platform"]

    def test_a_folder_under_the_old_services_folder_is_no_service(self, tmp_path: Path) -> None:
        assert "backend/services/devops" not in BackendLayout(a_tree(tmp_path)).service_folders()

    @pytest.mark.parametrize("folder", ["backend/services/devops", "backend/services/devops/"])
    def test_a_three_part_old_path_is_no_service_folder(self, folder: str) -> None:
        assert BackendLayout(Path()).is_service_folder(folder) is False

    def test_a_file_under_the_old_services_folder_is_in_no_old_service(self) -> None:
        service = BackendLayout(Path()).service_of("backend/services/devops/src/erp_devops/a.py")
        assert service != "backend/services/devops"

    def test_every_python_package_of_the_layout_is_found(self, tmp_path: Path) -> None:
        assert BackendLayout(a_tree(tmp_path)).package_folders() == [
            "backend/models",
            "backend/platform",
            "backend/shared/context",
            "sdk",
        ]

    def test_each_distribution_is_mapped_to_its_folder_by_its_normalised_name(self, tmp_path: Path) -> None:
        assert BackendLayout(a_tree(tmp_path)).distributions() == {
            "erp-models": "backend/models",
            "erp-context": "backend/shared/context",
            "platform": "backend/platform",
            "erp-sdk": "sdk",
        }

    @pytest.mark.parametrize(
        ("path", "service"),
        [
            ("backend/devops/src/erp_devops/a.py", "backend/devops"),
            ("backend/platform/src/erp_platform/a.py", "backend/platform"),
            ("backend/platform", "backend/platform"),
            ("backend/models/src/erp_models/a.py", None),
            ("backend/shared/context/src/a.py", None),
            ("backend/README.md", None),
            ("backend/.graphify/graph.svg", None),
            ("frontend/backoffice/src/main.ts", None),
        ],
    )
    def test_the_service_of_a_path_is_read_from_its_text(self, path: str, service: Optional[str]) -> None:
        assert BackendLayout(Path()).service_of(path) == service

    @pytest.mark.parametrize(
        ("path", "package"),
        [
            ("backend/platform/src/erp_platform/a.py", "backend/platform"),
            ("backend/devops/tests/test_a.py", "backend/devops"),
            ("backend/shared/context/src/a.py", "backend/shared/context"),
            ("backend/models/tests/test_a.py", "backend/models"),
            ("backend/README.md", None),
            ("tests/conventions/test_a.py", None),
        ],
    )
    def test_the_package_of_a_file_is_found_in_either_layout(self, path: str, package: Optional[str]) -> None:
        assert BackendLayout(Path()).package_of(path) == package

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("backend/platform/src", {"backend/platform"}),
            ("`backend/devops`, `frontend/devops`", {"backend/devops", "frontend/devops"}),
            ("backend/README.md", {"*"}),
        ],
    )
    def test_an_area_names_a_service_of_either_layout(self, text: str, expected: Set[str]) -> None:
        assert AreaResolver().areas(text, {}) == expected

    def test_a_service_of_the_new_layout_is_known_by_its_bare_name(self) -> None:
        resolver = AreaResolver()
        known = resolver.known_folders({"T1.01": {"area": "backend/sales"}})
        assert resolver.areas("the sales service", known) == {"backend/sales"}

    @pytest.mark.parametrize(
        ("area", "kind"),
        [
            ("backend/svc1", "🐳 service image"),
            ("backend/models", "📐 shared models"),
            ("backend/shared/lib1", "🧩 shared library"),
        ],
    )
    def test_a_service_area_of_either_layout_is_a_service_image_pilot(self, area: str, kind: str) -> None:
        kinds = PilotFinder.AREA_KINDS
        assert next(name for pattern, name in kinds if pattern.match(area)) == kind
