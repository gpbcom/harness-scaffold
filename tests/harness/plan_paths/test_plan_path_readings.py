"""The gate never refuses a plan whose references are all real: what a plan names without reading it as existing."""

from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from tests.harness.plan_paths.helpers import TICKET, a_task, make_tree, run_check, write_plan


class TestPlanPathReadings:
    @pytest.mark.parametrize(
        "brief",
        [
            "Write backend/<service>/src/<service_pkg>/api/ for each service.",
            "Lint frontend/*/src and backend/*/src.",
            "Move backend/devops/src/erp_devops/api/http/{runs,rights,audit}/ into api/v1/.",
            "See https://example.com/backend/nowhere/a.md for the layout.",
            "Call /v1/agent-runs/reads on the service.",
            "The fixture builds backend/sales/src/erp_sales/service/pricing.py in tmp_path.",
            "A tree such as backend/services/devops/README.md is rewritten.",
            "rewrite_text turns backend/services/devops/src/x.py into backend/devops/src/x.py.",
            "backend/services/ no longer exists since T1.37, services live at backend/devops/.",
            "Then delete backend/devops/src/erp_devops/api/http/ entirely.",
            "A line that states the move (backend/services/devops moved to backend/devops) stays.",
            "Keep api/v1 and read/write apart, and the ratio 3/4.",
            "Read docs/tickets/T9.99/EXPLAIN.md once the explainer has written it.",
            "Build the app into frontend/backoffice/dist/ and write logs/devops.log.",
            "Run tests/api/test_openapi.py of the service, then tests/locales of the front end.",
            "Run tests/convention/test_structure.py::TestStructure::test_five.",
            "The routes go beside T1.06's own routes, in backend/devops/src/erp_devops/api/app_factory.py.",
            'SpecsRetroConfig: SECTION = "specs.retro"; folder: str = "docs/harness/retro-specs" (safe).',
            "It sets `folder: str = \\\"docs/harness/retro-specs\\\"` and `x = 'docs/harness/retro-specs/coverage'`.",
            "Default coverage folder: docs/harness/retro-specs/coverage.",
            "Line backend/devops/src/erp_devops/api/app_factory.py:12 and docs/specs/02-functional/"
            "f25-devops-agents/business-rules/br-f25-11-agents-metered-and-audited.md#rule.",
        ],
    )
    def test_a_path_the_plan_does_not_read_as_existing_passes(self, tmp_path: Path, brief: str) -> None:
        write_plan(make_tree(tmp_path), [a_task("K02", brief)])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_plain_citation_of_a_missing_path_is_still_read(self, tmp_path: Path) -> None:
        write_plan(make_tree(tmp_path), [a_task("K02", "Edit docs/harness/retro-specs/coverage.md before the run.")])
        assert "K02: its brief cites docs/harness/retro-specs/coverage.md" in run_check(tmp_path).stdout

    def test_a_ticket_further_away_speaks_of_something_else(self, tmp_path: Path) -> None:
        brief = "It calls T1.04's reusable workflow with that prompt, `--mcp-config backend/devops/conf/agents.json`."
        owner = a_task("K03", "Write it.", files=["backend/devops/conf/agents.json"])
        write_plan(make_tree(tmp_path), [owner, a_task("K02", brief)])
        assert run_check(tmp_path).returncode == 0

    @pytest.mark.parametrize(
        "files",
        [
            ["backend/billing/src/erp_billing/billing_service.py", "backend/billing/README.md"],
            ["backend/billing/src/erp_billing/", "backend/billing/README.md", "backend/billing/.graphify/"],
        ],
    )
    def test_a_new_folder_a_task_builds_and_describes_passes(self, tmp_path: Path, files: List[str]) -> None:
        brief = "Create backend/billing/src/erp_billing/billing_service.py, then document backend/billing/README.md."
        done_when = "`python3 .claude/scripts/docs/readmes.py check --folder backend/billing` prints nothing."
        write_plan(make_tree(tmp_path), [a_task("K02", brief, files=files, done_when=done_when)])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_path_relative_to_its_package_counts_when_the_tree_ends_with_it(self, tmp_path: Path) -> None:
        write_plan(make_tree(tmp_path), [a_task("K02", "Keep tests/api/test_app_factory.py passing.")])
        assert run_check(tmp_path).returncode == 0

    def test_a_harness_task_reads_the_product_s_paths_as_fixture_data(self, tmp_path: Path) -> None:
        brief = "It leaves a line naming backend/services/devops unchanged."
        task = a_task("K02", brief, files=["tests/harness/plan_paths/test_x.py"])
        write_plan(make_tree(tmp_path), [task])
        assert run_check(tmp_path).returncode == 0

    def test_a_harness_task_still_has_its_harness_paths_read(self, tmp_path: Path) -> None:
        brief = "Follow the shape of .github/scripts/close_done.py."
        write_plan(make_tree(tmp_path), [a_task("K02", brief, files=["tests/harness/plan_paths/test_x.py"])])
        assert "K02: its brief cites .github/scripts/close_done.py" in run_check(tmp_path).stdout

    def test_a_folder_that_is_not_a_checkout_is_walked(self, tmp_path: Path) -> None:
        brief = f"Build in backend/devops/src/erp_devops/api/app_factory.py; read docs/tickets/{TICKET}/TICKET.md."
        write_plan(make_tree(tmp_path, with_git=False), [a_task("K02", brief)])
        result = run_check(tmp_path)
        assert (result.returncode, result.stdout) == (0, "")
