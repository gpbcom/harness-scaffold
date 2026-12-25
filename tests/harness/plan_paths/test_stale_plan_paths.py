"""The run gate refuses an approved plan whose paths its prerequisites did not build (TKT-3, TKT-11).

On 2026-12-01 T1.12 stopped twice mid-run: K25 was to build in ``T1.06's .../api/http/app_builder.py``, which T1.06
never built (it built ``AppFactory`` in ``api/app_factory.py``), and K26 owned the README and the graph of
``backend/services/``, which T1.37 had removed. Each stop cost a run, a plan change and the person's approval.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from bootstrap_harness.tickets.tree.state.task_definitions import TaskDefinitions
from tests.harness.plan_paths.helpers import (
    APP_BUILDER,
    K01,
    K25_FIXED,
    K25_STALE,
    K26_FIXED,
    K26_STALE,
    T5_12_CASES,
    T7_01_PLACES,
    T7_02_INCLUDES,
    T7_11_LAYOUT,
    TICKET,
    a_task,
    git,
    make_tree,
    run_check,
    write_plan,
)


class TestStalePlanPaths:
    def test_t1_12_k25_a_path_read_as_a_prerequisite_s_that_it_never_built_is_refused(self, tmp_path: Path) -> None:
        write_plan(make_tree(tmp_path), [K01, K25_STALE])
        result = run_check(tmp_path)
        assert result.returncode == 1
        assert (
            f"docs/tickets/{TICKET}/PLAN.md: K25: its brief reads {APP_BUILDER} as T1.06's, but it does not exist: "
            "T1.06 built something else."
        ) in result.stdout.splitlines()

    def test_t1_12_k26_the_readme_and_graph_of_a_removed_folder_are_refused(self, tmp_path: Path) -> None:
        write_plan(make_tree(tmp_path), [K01, K26_STALE])
        lines = run_check(tmp_path).stdout.splitlines()
        prefix = f"docs/tickets/{TICKET}/PLAN.md: K26: "
        assert (
            f"{prefix}owns backend/services/README.md, which describes the folder backend/services, but that folder "
            "does not exist and no task of the plan builds anything in it."
        ) in lines
        assert (
            f"{prefix}owns backend/services/.graphify, which describes the folder backend/services, but that folder "
            "does not exist and no task of the plan builds anything in it."
        ) in lines
        assert (
            f"{prefix}its done_when runs a command on the folder backend/services, which does not exist and in which "
            "no task of the plan builds anything."
        ) in lines
        assert not [line for line in lines if "backend/devops" in line]

    def test_the_t1_12_plan_as_the_person_fixed_it_passes_silently(self, tmp_path: Path) -> None:
        write_plan(make_tree(tmp_path), [K01, K25_FIXED, K26_FIXED])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_cited_path_no_task_creates_is_refused(self, tmp_path: Path) -> None:
        brief = "Follow backend/platform/src/erp_platform/models/config/platform_config.py for the shape."
        write_plan(make_tree(tmp_path), [a_task("K02", brief)])
        result = run_check(tmp_path)
        assert result.returncode == 1
        assert result.stdout.splitlines() == [
            f"docs/tickets/{TICKET}/PLAN.md: K02: its brief cites "
            "backend/platform/src/erp_platform/models/config/platform_config.py, which does not exist and which no "
            "task of the plan creates."
        ]

    def test_a_wrong_command_path_in_a_done_when_is_refused(self, tmp_path: Path) -> None:
        done_when = "`python3 .claude/scripts/tickets/check_plan.py T9.99` prints nothing."
        write_plan(make_tree(tmp_path), [a_task("K02", "Do it.", done_when=done_when)])
        assert "K02: its done_when cites .claude/scripts/tickets/check_plan.py" in run_check(tmp_path).stdout

    def test_an_attributed_path_is_refused_even_when_a_task_of_the_plan_owns_it(self, tmp_path: Path) -> None:
        brief = f"T1.06 built {APP_BUILDER}: extend it."
        write_plan(make_tree(tmp_path), [a_task("K02", brief, files=[APP_BUILDER])])
        assert f"K02: its brief reads {APP_BUILDER} as T1.06's" in run_check(tmp_path).stdout

    def test_a_task_already_integrated_is_not_read_again(self, tmp_path: Path) -> None:
        plan = write_plan(make_tree(tmp_path), [K01, K25_STALE])
        state = tmp_path / ".git" / "erp" / TICKET / "state.json"
        state.parent.mkdir(parents=True)
        held: Dict[str, JsonValue] = {"ticket": TICKET, "integrated": ["K25"], "tree": ""}
        TaskDefinitions().record(plan, held, ["K25"])
        state.write_text(json.dumps(held), encoding="utf-8")
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_task_integrated_with_no_recorded_definition_is_read_again(self, tmp_path: Path) -> None:
        write_plan(make_tree(tmp_path), [K01, K25_STALE])
        state = tmp_path / ".git" / "erp" / TICKET / "state.json"
        state.parent.mkdir(parents=True)
        state.write_text(json.dumps({"ticket": TICKET, "integrated": ["K25"], "tree": ""}), encoding="utf-8")
        result = run_check(tmp_path)
        assert result.returncode == 1
        assert "K25: its brief reads" in result.stdout

    def test_an_integrated_task_changed_since_is_read_again(self, tmp_path: Path) -> None:
        write_plan(make_tree(tmp_path), [K01, K25_STALE])
        state = tmp_path / ".git" / "erp" / TICKET / "state.json"
        state.parent.mkdir(parents=True)
        held = {"ticket": TICKET, "integrated": ["K25"], "tree": "", "definitions": {"K25": "as integrated"}}
        state.write_text(json.dumps(held), encoding="utf-8")
        result = run_check(tmp_path)
        assert result.returncode == 1
        assert "K25: its brief reads" in result.stdout

    def test_a_path_on_origin_develop_counts_although_the_checkout_lacks_it(self, tmp_path: Path) -> None:
        make_tree(tmp_path)
        merged = tmp_path / "backend" / "devops" / "src" / "erp_devops" / "api" / "audit_router.py"
        merged.write_text("router = None\n", encoding="utf-8")
        git(tmp_path, "add", "-A")
        git(tmp_path, "commit", "-q", "-m", "develop")
        git(tmp_path, "update-ref", "refs/remotes/origin/develop", "HEAD")
        git(tmp_path, "rm", "-q", str(merged.relative_to(tmp_path)))
        write_plan(tmp_path, [a_task("K02", "Extend backend/devops/src/erp_devops/api/audit_router.py.")])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    def test_t1_06_a_product_task_reads_the_harness_paths_it_generates_as_its_data(self, tmp_path: Path) -> None:
        brief = (
            'List `FileSpec(kind=RULE, path=".claude/rules/index.md", template="claude-code/rules/index")`, '
            "then `.claude/settings.json` and `.github/workflows/hscaffold.yml`, with their kinds."
        )
        task = a_task("K02", brief, files=["tests/extension/adapter/ai/claude_code/test_claude_code_adapter_files.py"])
        task["interface"] = 'The rules index is `path=".claude/rules/index.md"` in the project the adapter writes.'
        write_plan(make_tree(tmp_path), [task])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_product_task_still_runs_its_done_when_commands_against_the_repository(self, tmp_path: Path) -> None:
        done_when = "`python3 .claude/scripts/rules/index.py check` prints nothing."
        files = ["tests/extension/adapter/ai/claude_code/test_claude_code_adapter_files.py"]
        write_plan(make_tree(tmp_path), [a_task("K02", "Do it.", files=files, done_when=done_when)])
        assert "K02: its done_when cites .claude/scripts/rules/index.py" in run_check(tmp_path).stdout

    def test_a_harness_task_still_reads_the_harness_paths_it_cites(self, tmp_path: Path) -> None:
        brief = "Extend .claude/scripts/rules/index.py with the new rule."
        files = [".claude/scripts/rules/rule_index.py"]
        write_plan(make_tree(tmp_path), [a_task("K02", brief, files=files)])
        assert "K02: its brief cites .claude/scripts/rules/index.py" in run_check(tmp_path).stdout

    def test_t5_22_k04_a_test_task_reads_made_up_paths_as_the_data_of_its_fixtures(self, tmp_path: Path) -> None:
        brief = (
            "test_catalog.py: with the shipped catalogue, migrations/0001.sql and src/shop/models/order.py are "
            "storage, Dockerfile, charts/shop/Chart.yaml and infra/helm/values.yaml are an image or a chart, "
            "compose.yaml and docker-compose.yml are a Compose file, and "
            "docs/specs/02-functional/f01-shop/data/e-f1-01-order.md and docs/technical/data/data-model.md are data "
            "model pages."
        )
        files = [
            "tests/module/ticket/plan/question/detection/test_catalog.py",
            "tests/module/ticket/plan/question/detection/test_detection.py",
        ]
        write_plan(make_tree(tmp_path), [a_task("K04", brief, files=files)])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_test_task_still_has_a_missing_page_of_an_existing_folder_refused(self, tmp_path: Path) -> None:
        page = "docs/specs/02-functional/f25-devops-agents/business-rules/br-f25-12-agents-audited.md"
        files = ["tests/module/ticket/plan/question/detection/test_detection.py"]
        write_plan(make_tree(tmp_path), [a_task("K04", f"Follow {page} for the rule.", files=files)])
        assert f"K04: its brief cites {page}, which does not exist" in run_check(tmp_path).stdout

    def test_a_task_that_owns_code_beside_its_tests_still_has_made_up_paths_refused(self, tmp_path: Path) -> None:
        brief = "docs/technical/data/data-model.md is a data model page."
        files = [
            "tests/module/ticket/plan/question/detection/test_detection.py",
            "src/hscaffold/module/ticket/plan/question/detection/detection.py",
        ]
        write_plan(make_tree(tmp_path), [a_task("K04", brief, files=files)])
        assert "K04: its brief cites docs/technical/data/data-model.md" in run_check(tmp_path).stdout

    def test_a_test_task_still_runs_its_done_when_commands_against_the_repository(self, tmp_path: Path) -> None:
        done_when = (
            "`uv run pytest tests/module/ticket/plan/question/detection` and `cat docs/technical/data/data-model.md`."
        )
        files = ["tests/module/ticket/plan/question/detection/test_detection.py"]
        write_plan(make_tree(tmp_path), [a_task("K04", "Write the tests.", files=files, done_when=done_when)])
        assert "K04: its done_when cites docs/technical/data" in run_check(tmp_path).stdout

    def test_t3_35_k05_a_test_task_writing_in_tmp_path_reads_its_paths_as_fixture_data(self, tmp_path: Path) -> None:
        brief = (
            "Write the files in `tmp_path`. One class per file.\n\n"
            "1. `test_project.py`, the kind of each file:\n"
            "   - `src/a.py`, `README.md`, `docs/guide.md`, `docs/tickets/LESSONS.md`, `.github/workflows/ci.yml`, "
            "`docs/specs/mockup.html`: `file`, parametrised."
        )
        files = ["tests/module/spec/impact/project/test_project.py", "tests/module/spec/impact/project/test_skip.py"]
        write_plan(make_tree(tmp_path), [a_task("K05", brief, files=files)])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_test_task_writing_in_tmp_path_still_has_a_missing_linked_page_refused(self, tmp_path: Path) -> None:
        page = "docs/specs/02-functional/f25-devops-agents/business-rules/br-f25-12-agents-audited.md"
        brief = f"Specifications: [BR-F25-12]({page}). Write the files in `tmp_path`: `docs/guide.md` is a file."
        files = ["tests/module/spec/impact/project/test_project.py"]
        write_plan(make_tree(tmp_path), [a_task("K05", brief, files=files)])
        lines = run_check(tmp_path).stdout.splitlines()
        assert lines == [
            f"docs/tickets/{TICKET}/PLAN.md: K05: its brief cites {page}, which does not exist and which no task of "
            "the plan creates."
        ]

    def test_a_task_that_owns_code_still_has_its_missing_paths_refused_in_tmp_path(self, tmp_path: Path) -> None:
        brief = "Write the files in `tmp_path`: `docs/guide.md` is a file."
        files = ["tests/module/spec/impact/project/test_project.py", "src/hscaffold/module/spec/impact/project.py"]
        write_plan(make_tree(tmp_path), [a_task("K05", brief, files=files)])
        assert "K05: its brief cites docs/guide.md, which does not exist" in run_check(tmp_path).stdout

    def test_a_test_task_writing_in_tmp_path_still_has_its_done_when_paths_refused(self, tmp_path: Path) -> None:
        done_when = "`uv run pytest tests/module/spec/impact/project` passes and `cat docs/guide.md` prints it."
        brief = "Write the files in `tmp_path`."
        files = ["tests/module/spec/impact/project/test_project.py"]
        write_plan(make_tree(tmp_path), [a_task("K05", brief, files=files, done_when=done_when)])
        assert "K05: its done_when cites docs/guide.md" in run_check(tmp_path).stdout

    @pytest.mark.parametrize(
        "files",
        [
            [
                "src/hscaffold/module/adoption/scan/place/__init__.py",
                "src/hscaffold/module/adoption/scan/place/place.py",
            ],
            ["tests/module/adoption/scan/place/test_place.py"],
        ],
    )
    def test_t7_01_a_folder_quoted_beside_other_candidates_in_code_is_data(
        self, tmp_path: Path, files: List[str]
    ) -> None:
        task = a_task("K27", f"Write PlaceFinder:\n{T7_01_PLACES}", files=files)
        task["interface"] = T7_01_PLACES
        write_plan(make_tree(tmp_path), [task])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    @pytest.mark.parametrize(
        ("brief", "files", "done_when"),
        [
            (
                f"{T7_01_PLACES}\nRead docs/specifications/index.md first.",
                ["src/hscaffold/module/place.py"],
                "It works.",
            ),
            ('It reads `open("docs/specifications/index.md")`.', ["src/hscaffold/module/place.py"], "It works."),
            ('`PAGES = ("docs/specifications/index.md")` is one page.', ["src/hscaffold/module/place.py"], "It works."),
            ("Write it.", ["src/hscaffold/module/place.py"], f"`cat docs/specifications/index.md` and {T7_01_PLACES}"),
            (
                'AREAS = (".claude/rules", ".claude/specifications/index.md") are read.',
                [".claude/scripts/rules/rule_index.py"],
                "It works.",
            ),
        ],
    )
    def test_a_missing_path_quoted_alone_in_a_done_when_or_by_a_harness_task_is_still_refused(
        self, tmp_path: Path, brief: str, files: List[str], done_when: str
    ) -> None:
        write_plan(make_tree(tmp_path), [a_task("K27", brief, files=files, done_when=done_when)])
        result = run_check(tmp_path)
        assert result.returncode == 1
        assert "specifications/index.md, which does not exist" in result.stdout

    @pytest.mark.parametrize(
        "files",
        [
            [
                "src/hscaffold/extension/adapter/ai/instruction/__init__.py",
                "src/hscaffold/extension/adapter/ai/instruction/reader.py",
            ],
            ["tests/extension/adapter/ai/instruction/test_reader.py"],
        ],
    )
    def test_t7_02_k10_a_product_task_reads_its_include_targets_as_data(self, tmp_path: Path, files: List[str]) -> None:
        task = a_task("K10", f"Write InstructionReader.\n{T7_02_INCLUDES}", files=files)
        task["interface"] = T7_02_INCLUDES
        write_plan(make_tree(tmp_path), [task])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    @pytest.mark.parametrize(
        ("brief", "files", "done_when", "refused"),
        [
            (
                "Read docs/rules.md first.",
                ["src/hscaffold/module/reader.py"],
                "It works.",
                "its brief cites docs/rules.md",
            ),
            (
                f"{T7_02_INCLUDES}Then read docs/specifications/index.md first.",
                ["src/hscaffold/module/reader.py"],
                "It works.",
                "its brief cites docs/specifications/index.md",
            ),
            (
                "Write it.",
                ["src/hscaffold/module/reader.py"],
                "`See @docs/rules.md.` gives `docs/rules.md`.",
                "its done_when cites docs/rules.md",
            ),
            (
                "`See @.claude/rules/style.md.` gives `.claude/rules/style.md`.",
                [".claude/scripts/rules/rule_index.py"],
                "It works.",
                "its brief cites .claude/rules/style.md",
            ),
        ],
    )
    def test_a_path_with_no_include_a_done_when_include_or_a_harness_include_is_still_refused(
        self, tmp_path: Path, brief: str, files: List[str], done_when: str, refused: str
    ) -> None:
        write_plan(make_tree(tmp_path), [a_task("K10", brief, files=files, done_when=done_when)])
        result = run_check(tmp_path)
        assert result.returncode == 1
        assert f"K10: {refused}, which does not exist" in result.stdout

    @pytest.mark.parametrize(
        "files",
        [
            [
                "src/hscaffold/module/adoption/importer/__init__.py",
                "src/hscaffold/module/adoption/importer/exception/importer_errors.py",
            ],
            [
                "src/hscaffold/module/adoption/importer/source/source.py",
                "src/hscaffold/module/adoption/importer/source/bmad/bmad.py",
            ],
        ],
    )
    def test_t7_11_k08_a_product_task_reads_the_files_of_a_layout_its_code_reads_as_data(
        self, tmp_path: Path, files: List[str]
    ) -> None:
        page = "docs/specs/02-functional/f25-devops-agents/business-rules/br-f25-11-agents-metered-and-audited.md"
        task = a_task("K08", f"Specifications: UC-F2-08 ({page}).\n\n{T7_11_LAYOUT}", files=files)
        task["interface"] = T7_11_LAYOUT
        write_plan(make_tree(tmp_path), [task])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    @pytest.mark.parametrize(
        ("brief", "files", "done_when", "refused"),
        [
            (
                f"{T7_11_LAYOUT}\nFollow docs/specs/02-functional/f25-devops-agents/business-rules/"
                "br-f25-12-audited.md.",
                ["src/hscaffold/module/adoption/importer/source/bmad/bmad.py"],
                "It works.",
                "its brief cites docs/specs/02-functional/f25-devops-agents/business-rules/br-f25-12-audited.md",
            ),
            (
                'Read docs/prd.md first, then write `FOLDER = "docs"`.',
                ["src/hscaffold/module/adoption/importer/source/bmad/bmad.py"],
                "It works.",
                "its brief cites docs/prd.md",
            ),
            (
                T7_11_LAYOUT,
                ["src/hscaffold/module/adoption/importer/source/bmad/bmad.py"],
                "`cat docs/prd.md` prints it.",
                "its done_when cites docs/prd.md",
            ),
            (
                f"{T7_11_LAYOUT}    It extends T7.01's docs/reader.md.",
                ["src/hscaffold/module/adoption/importer/source/bmad/bmad.py"],
                "It works.",
                "its brief reads docs/reader.md as T7.01's, but it does not exist",
            ),
            (
                'ROOT = "tests"; it reads tests/harness/plan_paths/test_reader.py.',
                ["src/hscaffold/module/adoption/importer/source/bmad/bmad.py"],
                "It works.",
                "its brief cites tests/harness/plan_paths/test_reader.py",
            ),
            (
                'FOLDER = ".claude"; marker: .claude/rules/prd.md is a file.',
                [".claude/scripts/rules/rule_index.py"],
                "It works.",
                "its brief cites .claude/rules/prd.md",
            ),
        ],
    )
    def test_a_layout_path_in_another_paragraph_a_done_when_a_package_or_a_harness_task_is_still_refused(
        self, tmp_path: Path, brief: str, files: List[str], done_when: str, refused: str
    ) -> None:
        write_plan(make_tree(tmp_path), [a_task("K08", brief, files=files, done_when=done_when)])
        result = run_check(tmp_path)
        assert result.returncode == 1
        assert f"K08: {refused}" in result.stdout

    def test_t5_12_k08_a_test_task_reads_an_inline_list_of_its_inputs_as_data(self, tmp_path: Path) -> None:
        files = [
            "tests/module/ticket/phase/graph/test_graph.py",
            "tests/module/ticket/phase/exception/test_ticket_phase_errors.py",
        ]
        task = a_task("K08", f"Write the tests of `CodeGraphPath`.\n\n{T5_12_CASES}", files=files)
        write_plan(make_tree(tmp_path), [task])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    @pytest.mark.parametrize(
        ("brief", "files", "done_when", "refused"),
        [
            (
                "Read `docs/specs/README.md`, `docs/guide.md`, `docs/.graphify-notes.md` first.",
                ["tests/module/ticket/phase/graph/test_graph.py"],
                "It works.",
                "its brief cites docs/.graphify-notes.md",
            ),
            (
                "these are not: `graphify.py`, `docs/.graphify-notes.md`.",
                ["tests/module/ticket/phase/graph/test_graph.py"],
                "It works.",
                "its brief cites docs/.graphify-notes.md",
            ),
            (
                "Write the tests.",
                ["tests/module/ticket/phase/graph/test_graph.py"],
                "`cat docs/.graphify-notes.md`, `graphify.py`, `uv run pytest tests/module/ticket/phase/graph`.",
                "its done_when cites docs/.graphify-notes.md",
            ),
            (
                T5_12_CASES,
                ["tests/module/ticket/phase/graph/test_graph.py", "src/hscaffold/module/ticket/phase/graph/graph.py"],
                "It works.",
                "its brief cites docs/.graphify-notes.md",
            ),
        ],
    )
    def test_a_list_of_paths_only_a_done_when_list_or_a_task_owning_code_is_still_refused(
        self, tmp_path: Path, brief: str, files: List[str], done_when: str, refused: str
    ) -> None:
        write_plan(make_tree(tmp_path), [a_task("K08", brief, files=files, done_when=done_when)])
        result = run_check(tmp_path)
        assert result.returncode == 1
        assert f"K08: {refused}, which does not exist" in result.stdout
