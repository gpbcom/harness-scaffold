"""A change the documentation site is built from builds it and checks its links, as ``docs-site.yml`` does (L-225).

T9.73 put links to ``docs/specs/`` pages, which the site does not publish, in ``docs/technical/parity.md``: its
checks and its review passed, and its pull request failed CI's "Documentation site" on two broken links.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
import yaml

from bootstrap_harness.checks.kinds.documentation.site_checks import SiteChecks
from bootstrap_harness.checks.models.suite_selection import SuiteSelection
from bootstrap_harness.checks.selection.suite_mode import SuiteMode
from bootstrap_harness.checks.ticket_checks import TicketChecks
from bootstrap_harness.checks.ticket_verifier import TicketVerifier
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.checks.recording_commands import RecordingCommands
from tests.harness.checks.site.building_commands import BuildingCommands

WORKFLOW = Path(__file__).resolve().parents[4] / SiteChecks.WORKFLOW
PAGE = "docs/technical/parity.md"
NO_SITE_CHANGE = f"{SiteChecks.BUILD}: no file the documentation site is built from changed"


def site_run(
    root: Path,
    changed: List[str],
    runner: Optional[BuildingCommands] = None,
    selection: Optional[SuiteSelection] = None,
) -> Tuple[BuildingCommands, TicketChecks]:
    commands = runner if runner is not None else BuildingCommands()
    checks = TicketChecks("T9.73", root, changed, runner=commands, repository=root)
    checks.selection = selection
    SiteChecks().apply(checks, changed)
    return commands, checks


def workflow() -> JsonTypes.Object:
    loaded = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def build_steps() -> Dict[str, JsonTypes.Object]:
    jobs = workflow()["jobs"]
    assert isinstance(jobs, dict)
    assert isinstance(jobs["build"], dict)
    assert isinstance(jobs["build"]["steps"], list)
    return {str(step["name"]): step for step in jobs["build"]["steps"] if isinstance(step, dict) and "name" in step}


class TestChecksSite:
    def test_a_changed_page_builds_the_site_then_checks_its_links_in_a_folder_removed_after(
        self, tmp_path: Path
    ) -> None:
        runner, checks = site_run(tmp_path, [PAGE])
        site = runner.site
        assert site is not None
        assert site.name == SiteChecks.SITE_FOLDER
        assert site != tmp_path / "site"
        assert runner.commands == [
            ["uv", "run", "--locked", "mkdocs", "build", "--strict", "--site-dir", str(site)],
            ["uv", "run", "--no-project", "python", "packaging/site/link.py"],
        ]
        assert runner.calls[1][1] == {SiteChecks.FOLDER_VARIABLE: str(site)}
        assert runner.seen == [True, True]
        assert not site.exists()
        assert checks.passed == [SiteChecks.BUILD, SiteChecks.LINKS]
        evidence = tmp_path / "docs/tickets/T9.73/tests-evidences"
        assert (evidence / "site-build.txt").is_file()
        assert (evidence / "site-links.txt").is_file()

    @pytest.mark.parametrize(
        "changed",
        [
            "docs/index.md",
            "docs/specs/ids.json",
            "mkdocs.yml",
            "assets/logo.svg",
            "packaging/site/link.py",
            ".github/workflows/docs-site.yml",
        ],
    )
    def test_a_file_the_workflow_watches_runs_the_site_checks(self, tmp_path: Path, changed: str) -> None:
        runner, checks = site_run(tmp_path, ["src/hscaffold/core/x.py", changed])
        assert len(runner.commands) == 2
        assert NO_SITE_CHANGE not in checks.not_applicable

    @pytest.mark.parametrize(
        "changed",
        ["src/hscaffold/core/x.py", "README.md", "docsx/page.md", "packaging/demo/x.py", ".github/workflows/ci.yml"],
    )
    def test_a_file_the_workflow_does_not_watch_runs_no_site_check(self, tmp_path: Path, changed: str) -> None:
        runner, checks = site_run(tmp_path, [changed])
        assert runner.commands == []
        assert checks.not_applicable == [NO_SITE_CHANGE]

    def test_the_watched_paths_are_those_of_the_workflow(self) -> None:
        triggers = next(value for key, value in workflow().items() if key in ("on", True))
        assert isinstance(triggers, dict)
        assert isinstance(triggers["pull_request"], dict)
        assert tuple(triggers["pull_request"]["paths"]) == SiteChecks.WATCHED

    def test_the_commands_are_those_of_the_workflow_s_steps(self, tmp_path: Path) -> None:
        runner, _ = site_run(tmp_path, [PAGE])
        build, links = runner.commands
        steps = build_steps()
        assert steps["Build"]["run"] == " ".join([*build[:-1], "site"])
        assert steps["Links"]["run"] == " ".join(links)
        build_env, links_env = steps["Build"]["env"], steps["Links"]["env"]
        assert isinstance(build_env, dict)
        assert isinstance(links_env, dict)
        assert set(runner.calls[0][1]) == set(build_env) == {SiteChecks.COPYRIGHT_VARIABLE}
        assert set(runner.calls[1][1]) == set(links_env) == {SiteChecks.FOLDER_VARIABLE}

    def test_a_site_that_does_not_build_fails_on_the_changed_page_and_checks_no_link(self, tmp_path: Path) -> None:
        out = "WARNING -  Doc file 'technical/parity.md' contains a link '../specs/x.md', not found.\nAborted."
        runner, checks = site_run(tmp_path, ["src/hscaffold/core/x.py", PAGE], BuildingCommands(out=out, build_code=1))
        assert len(runner.commands) == 1
        assert [(failure["check"], failure["file"], failure["environment"]) for failure in checks.failures] == [
            (SiteChecks.BUILD, PAGE, False)
        ]
        assert f"{SiteChecks.LINKS}: the site did not build" in checks.not_applicable
        assert runner.site is not None
        assert not runner.site.exists()

    def test_a_broken_link_fails_on_the_changed_page(self, tmp_path: Path) -> None:
        out = "technical/parity/index.html: ../../specs/x/\nThe check of site found 1 broken links."
        _, checks = site_run(tmp_path, [PAGE], BuildingCommands(code=1, out=out))
        assert [(failure["check"], failure["file"], failure["environment"]) for failure in checks.failures] == [
            (SiteChecks.LINKS, PAGE, False)
        ]

    def test_a_missing_mkdocs_is_flagged_for_the_person(self, tmp_path: Path) -> None:
        out = "error: Failed to spawn: `mkdocs`\n  cause: No such file or directory (os error 2)"
        _, checks = site_run(tmp_path, [PAGE], BuildingCommands(out=out, build_code=2))
        assert [failure["environment"] for failure in checks.failures] == [True]

    def test_a_selected_round_judges_the_files_changed_since_the_full_run(self, tmp_path: Path) -> None:
        elsewhere = SuiteSelection(SuiteMode.SELECTED, "r", files=("src/hscaffold/core/x.py",))
        runner, checks = site_run(tmp_path, [PAGE], selection=elsewhere)
        assert runner.commands == []
        assert checks.not_applicable == [NO_SITE_CHANGE]
        runner, _ = site_run(tmp_path, [], selection=SuiteSelection(SuiteMode.SELECTED, "r", files=(PAGE,)))
        assert len(runner.commands) == 2

    def test_the_verifier_runs_the_site_checks(self, tmp_path: Path) -> None:
        assert any(isinstance(kind, SiteChecks) for kind in TicketVerifier(RecordingCommands(), tmp_path).kinds)
