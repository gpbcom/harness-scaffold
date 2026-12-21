from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.page.enums import SpecPageVariant
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.spec.exception import SESpecInterfaceMissing, SESpecOwnerFolderMissing, SESpecPageRequestInvalid
from hscaffold.module.spec.page.creation import SpecPageCreation


class TestScreenCreation:
    CONFIG_TEXT = (
        "project:\n"
        "  name: demo\n"
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "project-management:\n"
        "  tool: none\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
        "modules:\n"
        "  specs: true\n"
    )
    GUI_TEXT = "gui:\n  interfaces:\n  - name: backoffice\n    kind: web\n"
    SCREENS = "docs/specs/02-functional/f06-customers/screens"
    OVERRIDE = ".hscaffold/overrides/docs/specs/_templates/gui-screen.md"
    SCREEN_SECTIONS = [
        "## Purpose",
        "## Personas",
        "## Entry points",
        "## Wireframe",
        "## Fields and columns",
        "## Actions",
        "## States",
        "## Responsive behaviour",
        "## Accessibility",
        "## Components",
        "## Shown in",
        "## Open questions",
    ]
    LIST_SECTIONS = [
        "## Purpose",
        "## Personas",
        "## Entry points",
        "## Wireframe",
        "## Columns",
        "## Filters",
        "## Sorting",
        "## Bulk actions",
        "## Actions",
        "## States",
        "## Responsive behaviour",
        "## Accessibility",
        "## Components",
        "## Shown in",
        "## Open questions",
    ]

    def _project(self, tmp_path: Path, gui: bool = True, owner_folder: bool = True) -> Path:
        root = tmp_path / "project"
        home = tmp_path / "home"
        root.mkdir()
        home.mkdir()
        (root / "harness.yaml").write_text(self.CONFIG_TEXT + (self.GUI_TEXT if gui else ""), encoding="utf-8")
        self._write(root, "docs/specs/README.md", "# 🏠 Demo specifications\n")
        self._write(root, "docs/specs/02-functional/README.md", "# 🧩 Functional capabilities\n")
        if owner_folder:
            self._write(root, "docs/specs/02-functional/f06-customers/README.md", "# 👥 F6 Customers\n")
            contents = "\n".join(["| | ID | Page | Status |", "| --- | --- | --- | --- |"])
            self._write(root, f"{self.SCREENS}/README.md", f"# 🖥️ Screens\n\n## Contents\n\n{contents}\n")
        return root

    def _write(self, root: Path, relative: str, text: str) -> Path:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _flow(self, tmp_path: Path, root: Path) -> SpecPageCreation:
        return SpecPageCreation(ScopeRoots(project=root, home=tmp_path / "home"), folder=None, lock_timeout_s=None)

    def _snapshot(self, root: Path) -> Dict[str, Optional[bytes]]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes() if path.is_file() else None
            for path in sorted(root.rglob("*"))
        }

    def _headings(self, text: str) -> List[str]:
        return [DocumentHeading().words(line) for line in text.splitlines() if line.startswith("## ")]

    def _rows(self, text: str) -> List[str]:
        return [line for line in text.splitlines() if line.startswith("|")]

    def test_the_first_screen_of_f6_is_s_f6_01_and_the_next_is_s_f6_02(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        flow = self._flow(tmp_path, root)

        first = flow.create_all([SpecPageRequest(kind="s", owner="F6", title="Customer form")])[0]
        second = flow.create_all([SpecPageRequest(kind="s", owner="F6", title="Customer detail")])[0]

        assert first[0] == "S-F6-01"
        assert first[1].startswith(f"{self.SCREENS}/s-f6-01-")
        assert second[0] == "S-F6-02"
        assert second[1].startswith(f"{self.SCREENS}/s-f6-02-")

    def test_a_screen_has_the_sections_of_the_screen_template_with_states(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)

        _, path = self._flow(tmp_path, root).create_all([SpecPageRequest(kind="s", owner="F6", title="Customer form")])[
            0
        ]

        headings = self._headings((root / path).read_text(encoding="utf-8"))
        assert headings == self.SCREEN_SECTIONS
        assert "## States" in headings

    def test_a_screen_adds_a_row_to_the_contents_of_its_folder(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)

        _, path = self._flow(tmp_path, root).create_all([SpecPageRequest(kind="s", owner="F6", title="Customer form")])[
            0
        ]

        rows = self._rows((root / self.SCREENS / "README.md").read_text(encoding="utf-8"))
        assert rows[-1].startswith("| ")
        assert "S-F6-01" in rows[-1]
        assert "[Customer form](" in rows[-1]
        assert Path(path).name in rows[-1]

    def test_the_list_variant_has_the_sections_of_the_list_view_and_takes_the_next_id(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        flow = self._flow(tmp_path, root)
        flow.create_all([SpecPageRequest(kind="s", owner="F6", title="Customer form")])

        spec_id, path = flow.create_all(
            [SpecPageRequest(kind="s", owner="F6", title="Customer list", variant=SpecPageVariant.LIST)]
        )[0]

        assert spec_id == "S-F6-02"
        assert self._headings((root / path).read_text(encoding="utf-8")) == self.LIST_SECTIONS

    def test_a_batch_object_with_the_list_variant_uses_the_list_view_template(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        requests = [
            SpecPageRequest.model_validate({"kind": "s", "owner": "F6", "title": "Customer list", "variant": "list"})
        ]
        _, path = self._flow(tmp_path, root).create_all(requests)[0]

        assert self._headings((root / path).read_text(encoding="utf-8")) == self.LIST_SECTIONS

    def test_with_no_interface_a_screen_is_refused_and_nothing_changes(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, gui=False)
        before = self._snapshot(root)

        with pytest.raises(SESpecInterfaceMissing) as refused:
            self._flow(tmp_path, root).create_all([SpecPageRequest(kind="s", owner="F6", title="Customer form")])

        assert SESpecInterfaceMissing.EXIT_CODE == ExitCode.USAGE
        assert int(refused.value.exit_code) == 2
        assert refused.value.cause.startswith("No graphical interface declared")
        assert self._snapshot(root) == before

    def test_the_missing_interface_is_reported_before_a_missing_owner_folder(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, gui=False, owner_folder=False)
        before = self._snapshot(root)

        with pytest.raises(SESpecInterfaceMissing):
            self._flow(tmp_path, root).create_all([SpecPageRequest(kind="s", owner="F6", title="Customer form")])

        assert self._snapshot(root) == before

    def test_a_missing_owner_folder_is_still_reported_with_an_interface(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, owner_folder=False)

        with pytest.raises(SESpecOwnerFolderMissing):
            self._flow(tmp_path, root).create_all([SpecPageRequest(kind="s", owner="F6", title="Customer form")])

    def test_a_variant_of_another_kind_is_refused(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        before = self._snapshot(root)

        with pytest.raises(SESpecPageRequestInvalid):
            self._flow(tmp_path, root).create_all(
                [SpecPageRequest(kind="br", owner="F6", title="A rule", variant=SpecPageVariant.LIST)]
            )

        assert self._snapshot(root) == before

    def test_a_variant_given_with_a_batch_file_is_refused(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._write(root, "pages.json", '[{"kind": "s", "owner": "F6", "title": "Customer list"}]')
        before = self._snapshot(root)

        with pytest.raises(SESpecPageRequestInvalid):
            self._flow(tmp_path, root).new(None, None, None, "pages.json", "list")

        assert self._snapshot(root) == before

    def test_an_unknown_variant_is_refused(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        before = self._snapshot(root)

        with pytest.raises(SESpecPageRequestInvalid):
            self._flow(tmp_path, root).new("s", "F6", "Customer list", None, "grid")

        assert self._snapshot(root) == before

    def test_a_project_override_of_the_screen_template_is_used_for_the_page(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        override = (
            "# Screen\n\n## Purpose\n\n_Why._\n\n## States\n\n_Which states._\n\n"
            "## Review checklist\n\n_Who reviewed it._\n"
        )
        self._write(root, self.OVERRIDE, override)

        _, path = self._flow(tmp_path, root).create_all([SpecPageRequest(kind="s", owner="F6", title="Customer form")])[
            0
        ]

        assert self._headings((root / path).read_text(encoding="utf-8")) == self._headings(override)

    def test_a_business_rule_is_still_created_in_a_project_with_no_interface(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, gui=False)
        rules = "docs/specs/02-functional/f06-customers/business-rules"
        contents = "\n".join(["| | ID | Page | Status |", "| --- | --- | --- | --- |"])
        self._write(root, f"{rules}/README.md", f"# 📏 Business rules\n\n## Contents\n\n{contents}\n")

        spec_id, path = self._flow(tmp_path, root).create_all([SpecPageRequest(kind="br", owner="F6", title="A rule")])[
            0
        ]

        assert spec_id == "BR-F6-01"
        assert (root / path).is_file()
