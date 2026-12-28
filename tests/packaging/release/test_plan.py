from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, Optional

import pytest


class TestReleasePlan:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging" / "release" / "plan.py"

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("plan", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _pyproject(self, tmp_path: Path, text: str = '[project]\nname = "x"\nversion = "1.2.3"\n') -> Path:
        path = tmp_path / "pyproject.toml"
        path.write_text(text, encoding="utf-8")
        return path

    def _variables(
        self,
        tmp_path: Path,
        event: str = "push",
        ref_type: str = "tag",
        ref_name: str = "v1.2.3",
        dry_run: Optional[str] = None,
    ) -> Dict[str, str]:
        variables = {
            "GITHUB_EVENT_NAME": event,
            "GITHUB_REF_TYPE": ref_type,
            "GITHUB_REF_NAME": ref_name,
            "HSCAFFOLD_PYPROJECT": str(tmp_path / "pyproject.toml"),
        }
        if dry_run is not None:
            variables["HSCAFFOLD_DRY_RUN"] = dry_run
        return variables

    def _run(self, variables: Dict[str, str], tmp_path: Path) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process with the environment variables of its interface."""
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env["GITHUB_OUTPUT"] = str(tmp_path / "output.txt")
        env["GITHUB_STEP_SUMMARY"] = str(tmp_path / "summary.md")
        env.update(variables)
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )

    def _output(self, tmp_path: Path) -> str:
        path = tmp_path / "output.txt"
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def _published(self, version: str, ref_name: str) -> str:
        return f"The tag {ref_name} is a release tag: version {version} is built, verified and published."

    def _dry_run(self, version: str) -> str:
        return f"This run is a dry run: version {version} is built and verified, and nothing is published."

    def _not_a_release(self, version: str, ref_name: str) -> str:
        return (
            f"The ref {ref_name} is not a release tag: "
            f"version {version} is built and verified, and nothing is published."
        )

    def _site_test(self, version: str, ref_name: str) -> str:
        return (
            f"The tag {ref_name} is a site test tag: version {version} is built and verified, "
            "and only the site is published, to the test target."
        )

    def test_a_pushed_release_tag_of_the_project_version_is_published(self, tmp_path: Path) -> None:
        self._pyproject(tmp_path)
        result = self._run(self._variables(tmp_path), tmp_path)
        assert result.returncode == 0
        assert result.stdout == self._published("1.2.3", "v1.2.3") + "\n"
        assert self._output(tmp_path) == "version=1.2.3\ntag=v1.2.3\npublish=true\nsite-target=pages\n"

    def test_a_dispatched_dry_run_on_a_release_tag_publishes_nothing(self, tmp_path: Path) -> None:
        self._pyproject(tmp_path)
        result = self._run(self._variables(tmp_path, event="workflow_dispatch", dry_run="true"), tmp_path)
        assert result.returncode == 0
        assert result.stdout == self._dry_run("1.2.3") + "\n"
        assert self._output(tmp_path) == "version=1.2.3\ntag=v1.2.3\npublish=false\nsite-target=none\n"

    def test_a_dispatch_on_a_release_tag_without_a_dry_run_is_published(self, tmp_path: Path) -> None:
        self._pyproject(tmp_path)
        result = self._run(self._variables(tmp_path, event="workflow_dispatch", dry_run="false"), tmp_path)
        assert result.returncode == 0
        assert result.stdout == self._published("1.2.3", "v1.2.3") + "\n"
        assert self._output(tmp_path) == "version=1.2.3\ntag=v1.2.3\npublish=true\nsite-target=pages\n"

    @pytest.mark.parametrize(
        ("ref_type", "ref_name"),
        [("tag", "v1.2.3-dry.1"), ("tag", "v0.1.0.dev0"), ("tag", "1.2.3"), ("branch", "develop")],
    )
    def test_a_ref_that_is_not_a_release_tag_publishes_nothing(
        self, tmp_path: Path, ref_type: str, ref_name: str
    ) -> None:
        self._pyproject(tmp_path)
        result = self._run(self._variables(tmp_path, ref_type=ref_type, ref_name=ref_name), tmp_path)
        assert result.returncode == 0
        assert result.stdout == self._not_a_release("1.2.3", ref_name) + "\n"
        assert self._output(tmp_path) == "version=1.2.3\ntag=v1.2.3\npublish=false\nsite-target=none\n"

    def test_the_project_version_is_reported_for_a_ref_that_is_not_a_release_tag(self, tmp_path: Path) -> None:
        self._pyproject(tmp_path, '[project]\nversion = "4.5.6"\n')
        result = self._run(self._variables(tmp_path, ref_type="branch", ref_name="develop"), tmp_path)
        assert result.returncode == 0
        assert self._output(tmp_path) == "version=4.5.6\ntag=v4.5.6\npublish=false\nsite-target=none\n"

    @pytest.mark.parametrize(
        ("event", "ref_type", "ref_name", "dry_run", "publish"),
        [
            ("push", "tag", "v1.2.3", False, True),
            ("workflow_dispatch", "tag", "v1.2.3", False, True),
            ("pull_request", "tag", "v1.2.3", False, False),
            ("push", "tag", "v1.2.3", True, False),
            ("push", "branch", "v1.2.3", False, False),
        ],
    )
    def test_only_a_release_tag_of_a_releasing_event_outside_a_dry_run_is_published(
        self, event: str, ref_type: str, ref_name: str, dry_run: bool, publish: bool
    ) -> None:
        plan = self._module().ReleasePlan(event, ref_type, ref_name, dry_run, "1.2.3")
        assert plan.publish() is publish

    def test_the_version_is_stripped(self) -> None:
        plan = self._module().ReleasePlan("push", "tag", "v1.2.3", False, " 1.2.3 ")
        assert plan.version() == "1.2.3"

    @pytest.mark.parametrize("project_version", ["", "   "])
    def test_a_blank_project_version_is_refused(self, project_version: str) -> None:
        plan = self._module().ReleasePlan("push", "branch", "develop", False, project_version)
        with pytest.raises(ValueError, match=re.escape("The project version is blank.")):
            plan.version()

    def test_a_release_tag_of_another_version_is_refused(self, tmp_path: Path) -> None:
        self._pyproject(tmp_path)
        result = self._run(self._variables(tmp_path, ref_name="v1.2.4"), tmp_path)
        assert result.returncode == 1
        assert result.stdout == "The tag v1.2.4 does not match the project version 1.2.3.\n"
        assert self._output(tmp_path) == ""

    def test_a_missing_pyproject_gives_1_and_its_sentence(self, tmp_path: Path) -> None:
        result = self._run(self._variables(tmp_path), tmp_path)
        assert result.returncode == 1
        assert result.stdout == f"The file {tmp_path / 'pyproject.toml'} does not exist.\n"
        assert self._output(tmp_path) == ""

    @pytest.mark.parametrize(
        "text",
        ["[project\n", '[tool]\nversion = "1.2.3"\n', '[project]\nname = "x"\n', "[project]\nversion = 1\n"],
    )
    def test_an_unreadable_pyproject_gives_1_and_its_sentence(self, tmp_path: Path, text: str) -> None:
        path = self._pyproject(tmp_path, text)
        result = self._run(self._variables(tmp_path), tmp_path)
        assert result.returncode == 1
        assert result.stdout == f"The file {path} holds no project version.\n"
        assert self._output(tmp_path) == ""

    def test_reading_a_missing_file_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "pyproject.toml"
        with pytest.raises(FileNotFoundError, match=re.escape(f"The file {path} does not exist.")):
            self._module().ReleasePlan.project_version(path)

    def test_the_pyproject_of_the_working_folder_is_read_by_default(self, tmp_path: Path) -> None:
        self._pyproject(tmp_path)
        variables = self._variables(tmp_path)
        del variables["HSCAFFOLD_PYPROJECT"]
        result = self._run(variables, tmp_path)
        assert result.returncode == 0
        assert self._output(tmp_path) == "version=1.2.3\ntag=v1.2.3\npublish=true\nsite-target=pages\n"

    @pytest.mark.parametrize("name", ["GITHUB_EVENT_NAME", "GITHUB_REF_NAME"])
    def test_an_unset_variable_gives_2_and_its_sentence(self, tmp_path: Path, name: str) -> None:
        self._pyproject(tmp_path)
        variables = self._variables(tmp_path)
        del variables[name]
        result = self._run(variables, tmp_path)
        assert result.returncode == 2
        assert result.stdout == f"{name} is not set.\n"
        assert self._output(tmp_path) == ""

    @pytest.mark.parametrize(
        ("dry_run", "publish", "site_target"),
        [
            ("", "true", "pages"),
            ("false", "true", "pages"),
            (" FALSE ", "true", "pages"),
            ("true", "false", "none"),
            ("yes", "false", "none"),
            ("1", "false", "none"),
        ],
    )
    def test_the_dry_run_variable_is_parsed(self, tmp_path: Path, dry_run: str, publish: str, site_target: str) -> None:
        self._pyproject(tmp_path)
        result = self._run(self._variables(tmp_path, dry_run=dry_run), tmp_path)
        assert result.returncode == 0
        assert self._output(tmp_path) == f"version=1.2.3\ntag=v1.2.3\npublish={publish}\nsite-target={site_target}\n"

    def test_the_project_version_of_the_repository_is_read(self) -> None:
        version = self._module().ReleasePlan.project_version(self.ROOT / "pyproject.toml")
        assert isinstance(version, str)
        assert version.strip()

    def test_the_reason_is_appended_to_the_step_summary(self, tmp_path: Path) -> None:
        self._pyproject(tmp_path)
        (tmp_path / "summary.md").write_text("Earlier step.\n", encoding="utf-8")
        result = self._run(self._variables(tmp_path), tmp_path)
        assert result.returncode == 0
        summary = (tmp_path / "summary.md").read_text(encoding="utf-8")
        assert summary == "Earlier step.\n" + self._published("1.2.3", "v1.2.3") + "\n"

    def test_a_pushed_release_tag_publishes_the_site_to_pages(self) -> None:
        plan = self._module().ReleasePlan("push", "tag", "v1.2.3", False, "1.2.3")
        assert plan.publish() is True
        assert plan.site_target() == "pages"

    @pytest.mark.parametrize("event", ["push", "workflow_dispatch"])
    def test_a_site_test_tag_publishes_the_site_to_the_test_target_only(self, event: str) -> None:
        plan = self._module().ReleasePlan(event, "tag", "v1.2.3-site-test.1", False, "1.2.3")
        assert plan.site_target() == "test"
        assert plan.publish() is False

    @pytest.mark.parametrize(
        ("event", "ref_type", "ref_name", "dry_run"),
        [
            ("push", "tag", "v1.2.3", True),
            ("workflow_dispatch", "tag", "v1.2.3-site-test.1", True),
            ("push", "branch", "develop", False),
            ("push", "branch", "v1.2.3-site-test.1", False),
            ("pull_request", "tag", "v1.2.3", False),
            ("pull_request", "tag", "v1.2.3-site-test.1", False),
            ("push", "tag", "v1.2.3-dry.1", False),
            ("push", "tag", "v1.2.3-site-test", False),
        ],
    )
    def test_any_other_run_publishes_the_site_nowhere(
        self, event: str, ref_type: str, ref_name: str, dry_run: bool
    ) -> None:
        plan = self._module().ReleasePlan(event, ref_type, ref_name, dry_run, "1.2.3")
        assert plan.site_target() == "none"

    @pytest.mark.parametrize(
        ("ref_type", "ref_name", "expected"),
        [
            ("tag", "v1.2.3-site-test.1", True),
            ("tag", "v10.20.30-site-test.12", True),
            ("tag", "v1.2.3", False),
            ("tag", "v1.2.3-site-test", False),
            ("tag", "v1.2.3-site-test.1-rc", False),
            ("tag", "1.2.3-site-test.1", False),
            ("branch", "v1.2.3-site-test.1", False),
        ],
    )
    def test_only_a_tag_ref_named_as_a_site_test_is_a_test_tag(
        self, ref_type: str, ref_name: str, expected: bool
    ) -> None:
        plan = self._module().ReleasePlan("push", ref_type, ref_name, False, "1.2.3")
        assert plan.test_tag() is expected

    def test_a_site_test_tag_of_another_version_is_refused(self) -> None:
        plan = self._module().ReleasePlan("push", "tag", "v9.9.9-site-test.1", False, "1.2.3")
        with pytest.raises(ValueError, match=re.escape("v9.9.9-site-test.1")):
            plan.version()

    def test_a_site_test_tag_of_the_stripped_project_version_is_accepted(self) -> None:
        plan = self._module().ReleasePlan("push", "tag", "v1.2.3-site-test.1", False, " 1.2.3 ")
        assert plan.version() == "1.2.3"

    @pytest.mark.parametrize("event", ["push", "workflow_dispatch"])
    def test_the_reason_of_a_site_test_tag_says_only_the_site_is_published(self, event: str) -> None:
        plan = self._module().ReleasePlan(event, "tag", "v1.2.3-site-test.1", False, "1.2.3")
        assert plan.reason() == self._site_test("1.2.3", "v1.2.3-site-test.1")

    def test_a_site_test_tag_writes_its_target_and_publishes_nothing_else(self, tmp_path: Path) -> None:
        self._pyproject(tmp_path)
        result = self._run(self._variables(tmp_path, ref_name="v1.2.3-site-test.1"), tmp_path)
        assert result.returncode == 0
        assert result.stdout == self._site_test("1.2.3", "v1.2.3-site-test.1") + "\n"
        assert self._output(tmp_path) == "version=1.2.3\ntag=v1.2.3\npublish=false\nsite-target=test\n"
