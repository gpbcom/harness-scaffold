from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.spec.exception import SESpecOwnerFolderMissing
from hscaffold.module.spec.inventory.inventory import SpecInventory
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestInventory:
    ROUTES = (
        "from fastapi import APIRouter\n"
        "\n"
        "router = APIRouter()\n"
        "\n"
        "\n"
        "# Lists the items, UC-F4-01.\n"
        '@router.get("/items")\n'
        "def list_items() -> list:\n"
        "    return []\n"
        "\n"
        "\n"
        '@router.post("/items")\n'
        "def create_item() -> dict:\n"
        "    return {}\n"
        "\n"
        "\n"
        '@router.delete("/items/{item_id}")\n'
        "def delete_item(item_id: int) -> None:\n"
        "    return None\n"
    )
    ROUTER_TS = (
        "import Home from './views/Home.vue'\n"
        "import About from './views/About.vue'\n"
        "\n"
        "export const routes = [\n"
        "  { path: '/', component: Home },\n"
        "  { path: '/about', component: About },\n"
        "]\n"
    )
    TEST_ROUTE = '@router.get("/hidden")\ndef hidden() -> None:\n    return None\n'

    ############################
    # Internal Helpers Methods #
    ############################

    def _project(
        self, tmp_path: Path, typescript: bool = False, owners: Optional[Dict[str, str]] = None
    ) -> CheckProject:
        project = CheckProject(tmp_path)
        languages = "languages:\n- python\n" + ("- typescript\n" if typescript else "")
        text = CheckProject.CONFIG_TEXT.replace("languages:\n- python\n", languages) + "modules:\n  specs: true\n"
        if owners is not None:
            text += "specs:\n  owners:\n" + "".join(f"    {folder}: {owner}\n" for folder, owner in owners.items())
        (project.root / "harness.yaml").write_text(text, encoding="utf-8")
        return project

    def _write(self, project: CheckProject, relative: str, text: str) -> None:
        path = project.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _flow(self, project: CheckProject) -> SpecInventory:
        project.probe = TtyProbe(interactive=False)
        return SpecInventory(project.roots(), console=TerminalConsole(probe=project.probe))

    def _lines(self, project: CheckProject, owner: Optional[str] = None) -> List[List[str]]:
        code = self._flow(project).inventory(owner=owner)
        assert code == ExitCode.SUCCESS
        output = project.probe.output.getvalue()
        return [line.split("\t") for line in output.splitlines() if line]

    def _config(self, project: CheckProject) -> HarnessConfig:
        return HarnessConfigFile().load(project.root / "harness.yaml")

    def _of_kind(self, lines: List[List[str]], kind: str) -> List[List[str]]:
        return [line for line in lines if line[0] == kind]

    def _entries(self, project: CheckProject) -> List[Dict[str, JsonValue]]:
        code = self._flow(project).inventory(as_json=True)
        assert code == ExitCode.SUCCESS
        return json.loads(project.probe.output.getvalue())

    ############################
    # Publicly Exposed Methods #
    ############################

    def test_three_fastapi_routes_give_exactly_three_route_lines_with_their_file_and_line(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "api/routes.py", self.ROUTES)

        routes = self._of_kind(self._lines(project), "route")

        assert len(routes) == 3
        assert {line[2].split(":")[0] for line in routes} == {"api/routes.py"}
        lines = [int(line[2].split(":")[1]) for line in routes]
        assert lines == sorted(lines)
        assert 6 <= lines[0] <= 8
        assert 12 <= lines[1] <= 13
        assert 17 <= lines[2] <= 18
        assert all(len(line) == 5 for line in routes)

    def test_a_router_file_with_two_components_gives_two_screen_lines(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, typescript=True)
        self._write(project, "web/src/router.ts", self.ROUTER_TS)

        screens = self._of_kind(self._lines(project), "screen")

        assert len(screens) == 2
        assert {line[2].split(":")[0] for line in screens} == {"web/src/router.ts"}
        names = " ".join(line[1] for line in screens)
        assert "Home" in names
        assert "About" in names

    def test_an_item_citing_ids_in_its_lines_or_the_comment_above_is_owned_by_them(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "api/routes.py", self.ROUTES)

        routes = self._of_kind(self._lines(project), "route")

        first, second, third = routes
        assert first[3] == "F4"
        assert first[4] == "UC-F4-01"
        assert second[3] == "unowned"
        assert second[4] == ""
        assert third[3] == "unowned"

    def test_citations_are_listed_in_order_without_repeats(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(
            project,
            "api/routes.py",
            "from fastapi import APIRouter\n\nrouter = APIRouter()\n\n\n"
            "# BR-F4-02 and UC-F4-01, then BR-F4-02 again.\n"
            '@router.get("/items")\n'
            "def list_items() -> list:\n"
            "    # D1 and UC-F4-01\n"
            "    return []\n",
        )

        route = self._of_kind(self._lines(project), "route")[0]

        assert route[4] == "BR-F4-02, UC-F4-01, D1"
        assert route[3] == "F4"

    def test_an_item_without_citations_takes_the_owner_of_the_longest_folder_of_specs_owners(
        self, tmp_path: Path
    ) -> None:
        project = self._project(tmp_path, owners={"api": "F4", "api/legacy": "T01"})
        self._write(project, "api/routes.py", self.ROUTES.replace("# Lists the items, UC-F4-01.\n", ""))
        self._write(project, "api/legacy/old.py", self.ROUTES.replace("# Lists the items, UC-F4-01.\n", ""))

        routes = self._of_kind(self._lines(project), "route")

        owners = {line[2].split(":")[0]: line[3] for line in routes}
        assert owners == {"api/routes.py": "F4", "api/legacy/old.py": "T01"}

    def test_owner_filters_the_items_to_one_owner(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, owners={"api": "F4"})
        self._write(project, "api/routes.py", self.ROUTES)
        self._write(project, "jobs/routes.py", self.ROUTES.replace("# Lists the items, UC-F4-01.\n", ""))

        everything = self._lines(project)
        only_f4 = self._lines(project, owner="F4")
        only_unowned = self._lines(project, owner="unowned")

        assert len(everything) == 6
        assert {line[3] for line in only_f4} == {"F4"}
        assert len(only_f4) == 3
        assert {line[3] for line in only_unowned} == {"unowned"}
        assert len(only_unowned) == 3

    def test_an_unknown_owner_is_refused_naming_the_known_owners(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "api/routes.py", self.ROUTES)
        flow = self._flow(project)

        with pytest.raises(SESpecOwnerFolderMissing) as raised:
            flow.inventory(owner="F9")

        assert "F4" in str(raised.value)
        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert project.probe.output.getvalue() == ""

    def test_the_owner_unowned_is_accepted_even_when_no_item_is_unowned(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        flow = self._flow(project)

        flow.check_owner("unowned")
        flow.check_owner("F4")
        with pytest.raises(SESpecOwnerFolderMissing):
            flow.check_owner("T99")

    def test_json_prints_one_array_of_objects_with_the_seven_keys(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "api/routes.py", self.ROUTES)

        entries = self._entries(project)

        assert len(entries) == 3
        for entry in entries:
            assert set(entry) == {"kind", "name", "file", "line", "owner", "pack", "citations"}
            assert entry["kind"] == "route"
            assert entry["file"] == "api/routes.py"
            assert isinstance(entry["line"], int)
            assert isinstance(entry["citations"], list)
        assert entries[0]["citations"] == ["UC-F4-01"]
        assert entries[0]["owner"] == "F4"
        assert entries[1]["citations"] == []

    def test_json_of_a_project_without_items_is_an_empty_array(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)

        assert self._entries(project) == []

    def test_a_file_that_cannot_be_parsed_is_listed_as_unreadable_while_the_others_are_scanned(
        self, tmp_path: Path
    ) -> None:
        project = self._project(tmp_path)
        self._write(project, "api/routes.py", self.ROUTES)
        self._write(project, "api/broken.py", "def broken(:\n    return [\n")

        lines = self._lines(project)

        unreadable = self._of_kind(lines, "unreadable")
        assert len(unreadable) == 1
        assert unreadable[0][2].startswith("api/broken.py:")
        assert len(self._of_kind(lines, "route")) == 3

    def test_a_file_that_is_not_utf_8_gives_one_unreadable_item_named_after_the_file_at_line_1(
        self, tmp_path: Path
    ) -> None:
        project = self._project(tmp_path)
        self._write(project, "api/routes.py", self.ROUTES)
        (project.root / "api" / "latin.py").write_bytes(b"# caf\xe9\nvalue = 1\n")

        lines = self._lines(project)

        unreadable = self._of_kind(lines, "unreadable")
        assert len(unreadable) == 1
        assert "api/latin.py" in unreadable[0][1]
        assert unreadable[0][2] == "api/latin.py:1"
        assert len(self._of_kind(lines, "route")) == 3

    def test_an_unreadable_file_is_a_gap_in_the_json_output(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        (project.root / "latin.py").write_bytes(b"\xff\xfe\x00bad")

        entries = self._entries(project)

        assert [(entry["kind"], entry["file"], entry["line"]) for entry in entries] == [("gap", "latin.py", 1)]

    @pytest.mark.parametrize(
        "relative",
        [
            "node_modules/pkg/routes.py",
            "dist/routes.py",
            "build/routes.py",
            "__pycache__/routes.py",
            "venv/lib/routes.py",
            ".hidden/routes.py",
            ".venv/routes.py",
            "tests/routes.py",
            "test/routes.py",
            "e2e/routes.py",
            "api/test_routes.py",
            "api/routes_test.py",
            "api/conftest.py",
        ],
    )
    def test_skipped_folders_and_test_code_are_left_out(self, tmp_path: Path, relative: str) -> None:
        project = self._project(tmp_path)
        self._write(project, relative, self.TEST_ROUTE.replace("@router", "router = None\n@router", 1))
        self._write(project, "api/routes.py", self.ROUTES)

        files = {line[2].split(":")[0] for line in self._lines(project)}

        assert files == {"api/routes.py"}

    @pytest.mark.parametrize("relative", ["web/a.test.ts", "web/b.spec.ts", "web/e2e/router.ts"])
    def test_typescript_test_code_is_left_out(self, tmp_path: Path, relative: str) -> None:
        project = self._project(tmp_path, typescript=True)
        self._write(project, relative, self.ROUTER_TS)
        self._write(project, "web/src/router.ts", self.ROUTER_TS)

        files = {line[2].split(":")[0] for line in self._lines(project)}

        assert files == {"web/src/router.ts"}

    def test_items_are_sorted_by_file_then_line(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._write(project, "b/routes.py", self.ROUTES)
        self._write(project, "a/routes.py", self.ROUTES)

        positions: List[Tuple[str, int]] = []
        for line in self._lines(project):
            file, number = line[2].rsplit(":", 1)
            positions.append((file, int(number)))

        assert positions == sorted(positions)
        assert positions[0][0] == "a/routes.py"

    def test_every_file_of_the_project_is_unchanged_byte_for_byte(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, typescript=True, owners={"api": "F4"})
        self._write(project, "api/routes.py", self.ROUTES)
        self._write(project, "web/src/router.ts", self.ROUTER_TS)
        (project.root / "api" / "latin.py").write_bytes(b"# caf\xe9\n")
        before = project.snapshot()

        self._lines(project)
        self._entries(project)

        assert project.snapshot() == before

    def test_a_project_with_no_source_file_prints_nothing_and_succeeds(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)

        assert self._lines(project) == []

    def test_the_kinds_scanned_are_those_of_the_packs_of_the_project_in_the_order_of_kinds(
        self, tmp_path: Path
    ) -> None:
        (tmp_path / "one").mkdir()
        (tmp_path / "two").mkdir()
        python_only = self._project(tmp_path / "one")
        both = self._project(tmp_path / "two", typescript=True)
        flow_python = self._flow(python_only)
        flow_both = self._flow(both)

        python_kinds = flow_python.scanned_kinds(self._config(python_only))
        both_kinds = flow_both.scanned_kinds(self._config(both))

        assert [kind.value for kind in python_kinds] == ["route", "job", "event", "state", "screen"]
        assert [kind.value for kind in both_kinds] == ["route", "job", "event", "state", "screen"]

    @pytest.mark.parametrize(
        ("file", "expected"),
        [
            ("api/routes.py", True),
            ("web/src/router.ts", True),
            ("node_modules/x/index.ts", False),
            ("web/dist/app.ts", False),
            (".github/scripts/run.py", False),
            ("pkg/__pycache__/x.py", False),
            ("tests/routes.py", False),
            ("web/e2e/app.ts", False),
            ("api/test_routes.py", False),
            ("api/routes_test.py", False),
            ("api/conftest.py", False),
            ("web/app.test.ts", False),
            ("web/app.spec.ts", False),
        ],
    )
    def test_is_code_tells_source_from_skipped_folders_and_test_code(
        self, tmp_path: Path, file: str, expected: bool
    ) -> None:
        flow = self._flow(self._project(tmp_path))

        assert flow.is_code(file) is expected

    def test_items_of_a_file_no_pack_scans_is_none(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        flow = self._flow(project)
        config = self._config(project)

        assert flow.items_of(config, "notes.txt", "text") is None
        scanned = flow.items_of(config, "api/routes.py", self.ROUTES)
        assert scanned is not None
        assert len(scanned) == 3
