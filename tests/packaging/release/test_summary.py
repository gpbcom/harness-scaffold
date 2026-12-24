from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue


class TestReleaseSummary:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging" / "release" / "summary.py"
    SERVER = "https://github.com"
    REPOSITORY = "gpbcom/harness-scaffold"
    VERSION = "1.2.3"
    DESTINATIONS = {
        "homebrew": "gpbcom/homebrew-tap",
        "winget": "gpbcom/winget-pkgs",
        "scoop": "gpbcom/scoop-bucket",
    }
    CHANNELS = ("github-release", "pypi", "homebrew", "winget", "scoop", "install-shell", "install-powershell")
    RAW = "https://github.com/gpbcom/harness-scaffold/raw/v1.2.3/packaging/install"
    PUBLISHED = "This run published the release."
    DRY_RUN = "Dry run: this run built and verified every channel, and published nothing."
    UNREADABLE = "The jobs of the run cannot be read."

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("summary", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _arguments(
        self,
        publish: bool = True,
        destinations: Optional[Dict[str, str]] = None,
        server_url: str = SERVER,
    ) -> Tuple[str, bool, str, str, Dict[str, str]]:
        """Give the constructor arguments of a summary, with every destination configured unless others are given."""
        chosen = self.DESTINATIONS if destinations is None else destinations
        return self.VERSION, publish, server_url, self.REPOSITORY, chosen

    def _run(self, variables: Dict[str, str]) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process with only the given variables of its interface."""
        env = {key: value for key, value in os.environ.items() if not key.startswith(("HSCAFFOLD_", "GITHUB_"))}
        env["PYTHONUTF8"] = "1"
        env.update(variables)
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)],
            env=env,
            capture_output=True,
            encoding="utf-8",
            check=False,
            timeout=60,
        )

    def _jobs_file(self, tmp_path: Path, jobs: List[Dict[str, JsonValue]]) -> Path:
        path = tmp_path / "jobs.jsonl"
        path.write_text("".join(json.dumps(job) + "\n" for job in jobs), encoding="utf-8")
        return path

    def _variables(self, **extra: str) -> Dict[str, str]:
        variables = {
            "HSCAFFOLD_RELEASE_VERSION": self.VERSION,
            "HSCAFFOLD_PUBLISH": "true",
            "GITHUB_REPOSITORY": self.REPOSITORY,
        }
        variables.update(extra)
        return variables

    def _rows(self, text: str) -> Dict[str, Tuple[str, str]]:
        """Read the table of a summary as label to install cell and state."""
        rows: Dict[str, Tuple[str, str]] = {}
        for line in text.splitlines():
            if not line.startswith("| ") or line.startswith(("| Channel |", "| --- |")):
                continue
            label, rest = line[2:-2].split(" | ", 1)
            install, state = rest.rsplit(" | ", 1)
            rows[label] = (install, state)
        return rows

    def _states(self, results: Dict[str, str], outputs: Dict[str, str], publish: bool = True) -> List[Tuple[str, str]]:
        """Give the states of a summary as channel and state, in the order returned."""
        states = self._module().ReleaseSummary(*self._arguments(publish=publish)).states(results, outputs)
        return [(state.channel, state.state) for state in states]

    def test_the_channels_are_in_their_order(self) -> None:
        assert self._module().ReleaseSummary.CHANNELS == self.CHANNELS

    @pytest.mark.parametrize(
        ("channel", "expected"),
        [
            ("github-release", "https://github.com/gpbcom/harness-scaffold/releases/tag/v1.2.3"),
            ("pypi", "uv tool install harness-scaffold==1.2.3"),
            ("homebrew", "brew install gpbcom/tap/hscaffold"),
            ("winget", "winget install --id Gpbcom.HarnessScaffold --version 1.2.3"),
            (
                "scoop",
                "scoop bucket add hscaffold https://github.com/gpbcom/scoop-bucket; scoop install hscaffold/hscaffold",
            ),
            ("install-shell", f"curl -fsSL {RAW}/install.sh | HSCAFFOLD_VERSION=1.2.3 sh"),
            ("install-powershell", f"$env:HSCAFFOLD_VERSION = '1.2.3'; irm {RAW}/install.ps1 | iex"),
        ],
    )
    def test_each_channel_is_installed_by_its_pinned_string(self, channel: str, expected: str) -> None:
        assert self._module().ReleaseSummary(*self._arguments()).install(channel) == expected

    @pytest.mark.parametrize("channel", ["github-release", "scoop", "install-shell", "install-powershell"])
    def test_a_trailing_slash_of_the_server_url_is_dropped(self, channel: str) -> None:
        with_slash = self._module().ReleaseSummary(*self._arguments(server_url=self.SERVER + "/"))
        assert with_slash.install(channel) == self._module().ReleaseSummary(*self._arguments()).install(channel)

    @pytest.mark.parametrize(
        ("destination", "expected"),
        [
            ("acme/homebrew-tools", "brew install acme/tools/hscaffold"),
            ("acme/tools", "brew install acme/tools/hscaffold"),
            ("acme/my-homebrew-tools", "brew install acme/my-homebrew-tools/hscaffold"),
        ],
    )
    def test_only_a_leading_homebrew_prefix_is_stripped_from_the_tap(self, destination: str, expected: str) -> None:
        assert (
            self._module().ReleaseSummary(*self._arguments(destinations={"homebrew": destination})).install("homebrew")
            == expected
        )

    @pytest.mark.parametrize("channel", ["homebrew", "winget", "scoop"])
    @pytest.mark.parametrize("empty", [False, True], ids=["absent", "empty"])
    def test_a_channel_without_a_destination_says_not_configured(self, channel: str, empty: bool) -> None:
        destinations = {channel: ""} if empty else {}
        assert (
            self._module().ReleaseSummary(*self._arguments(destinations=destinations)).install(channel)
            == "not configured"
        )

    def test_an_unknown_channel_is_refused(self) -> None:
        with pytest.raises(ValueError, match=r"Unknown channel: 'snap'\."):
            self._module().ReleaseSummary(*self._arguments()).install("snap")

    def test_a_dry_run_gives_dry_run_for_every_channel(self) -> None:
        states = self._states({"publish-pypi": "success"}, {"publish-pypi": "published"}, publish=False)
        assert states == [(channel, "dry-run") for channel in self.CHANNELS]

    def test_each_state_is_a_channel_state_model(self) -> None:
        states = self._module().ReleaseSummary(*self._arguments()).states({}, {})
        assert isinstance(states, list)
        assert [type(state).__name__ for state in states] == ["ChannelState"] * len(self.CHANNELS)

    @pytest.mark.parametrize(
        ("results", "outputs", "expected"),
        [
            ({"publish-pypi": "success"}, {}, "published"),
            ({"publish-pypi": "success"}, {"publish-pypi": ""}, "published"),
            ({"publish-pypi": "success"}, {"publish-pypi": "published"}, "published"),
            ({"publish-pypi": "success"}, {"publish-pypi": "already-published"}, "already-published"),
            ({"publish-pypi": "success"}, {"publish-pypi": "not-configured"}, "not-configured"),
            ({"publish-pypi": "failure"}, {}, "failed"),
            ({"publish-pypi": "cancelled"}, {}, "failed"),
            ({"publish-pypi": "skipped"}, {}, "not-run"),
            ({}, {}, "not-run"),
        ],
    )
    def test_the_state_of_a_channel_follows_its_job(
        self, results: Dict[str, str], outputs: Dict[str, str], expected: str
    ) -> None:
        assert dict(self._states(results, outputs))["pypi"] == expected

    def test_each_channel_takes_the_state_of_its_own_job(self) -> None:
        results = {
            "publish-release": "success",
            "publish-pypi": "failure",
            "publish-tap": "skipped",
            "publish-winget": "success",
        }
        states = self._states(results, {"publish-winget": "already-published"})
        assert states == [
            ("github-release", "published"),
            ("pypi", "failed"),
            ("homebrew", "not-run"),
            ("winget", "already-published"),
            ("scoop", "not-run"),
            ("install-shell", "published"),
            ("install-powershell", "published"),
        ]

    @pytest.mark.parametrize("channel", ["install-shell", "install-powershell"])
    def test_the_install_scripts_follow_the_publication_of_the_release(self, channel: str) -> None:
        assert dict(self._states({"publish-release": "failure"}, {}))[channel] == "failed"

    @pytest.mark.parametrize(
        ("job", "expected"),
        [
            (("build", "failure", [("Set up", "success"), ("Freeze", "failure")]), "build failed at the step Freeze."),
            (("build", "failure", [("Freeze", "failure"), ("Upload", "failure")]), "build failed at the step Freeze."),
            (("build", "failure", [("Freeze", "success")]), "build failed."),
            (("build", "failure", []), "build failed."),
            (("build", "cancelled", [("Freeze", "cancelled")]), "build was cancelled."),
        ],
    )
    def test_a_failed_job_names_itself_and_its_failed_step(
        self, job: Tuple[str, str, List[Tuple[str, str]]], expected: str
    ) -> None:
        assert self._module().ReleaseSummary(*self._arguments()).failures([job]) == [expected]

    def test_failures_keep_the_job_order_and_ignore_successes_and_skips(self) -> None:
        jobs = [
            ("zeta", "cancelled", []),
            ("built", "success", [("Freeze", "success")]),
            ("skipped", "skipped", []),
            ("running", "", []),
            ("alpha", "failure", []),
        ]
        assert self._module().ReleaseSummary(*self._arguments()).failures(jobs) == [
            "zeta was cancelled.",
            "alpha failed.",
        ]

    @pytest.mark.parametrize(("publish", "sentence"), [(True, PUBLISHED), (False, DRY_RUN)])
    def test_the_text_opens_with_the_heading_the_sentence_and_the_table(self, publish: bool, sentence: str) -> None:
        summary = self._module().ReleaseSummary(*self._arguments(publish=publish))
        text = summary.text(summary.states({}, {}), [])
        assert text.split("\n")[:6] == [
            "## Release v1.2.3",
            "",
            sentence,
            "",
            "| Channel | Install | State |",
            "| --- | --- | --- |",
        ]

    def test_the_text_has_one_row_per_channel_in_order_and_ends_with_one_newline(self) -> None:
        summary = self._module().ReleaseSummary(*self._arguments())
        text = summary.text(summary.states({"publish-pypi": "success"}, {}), [])
        rows = self._rows(text)
        assert list(rows) == ["GitHub release", "PyPI", "Homebrew tap", "winget", "Scoop", "install.sh", "install.ps1"]
        assert rows["PyPI"] == ("uv tool install harness-scaffold==1.2.3", "published")
        assert rows["winget"][1] == "not-run"
        assert len(text.split("\n")) == 14
        assert text.endswith(" |\n")
        assert not text.endswith("\n\n")

    def test_a_channel_without_a_state_is_shown_as_not_run(self) -> None:
        rows = self._rows(self._module().ReleaseSummary(*self._arguments()).text([], []))
        assert [state for _, state in rows.values()] == ["not-run"] * len(self.CHANNELS)

    def test_only_the_channels_without_a_state_are_shown_as_not_run(self) -> None:
        summary = self._module().ReleaseSummary(*self._arguments())
        given = [state for state in summary.states({"publish-pypi": "success"}, {}) if state.channel == "pypi"]
        rows = self._rows(summary.text(given, []))
        assert rows["PyPI"][1] == "published"
        assert [state for label, (_, state) in rows.items() if label != "PyPI"] == ["not-run"] * 6

    def test_a_pipe_of_an_install_command_is_escaped_in_its_cell(self) -> None:
        rows = self._rows(self._module().ReleaseSummary(*self._arguments()).text([], []))
        assert rows["install.sh"][0] == f"curl -fsSL {self.RAW}/install.sh \\| HSCAFFOLD_VERSION=1.2.3 sh"
        assert rows["install.ps1"][0] == f"$env:HSCAFFOLD_VERSION = '1.2.3'; irm {self.RAW}/install.ps1 \\| iex"

    def test_the_failures_are_listed_under_their_heading(self) -> None:
        text = self._module().ReleaseSummary(*self._arguments()).text([], ["build failed.", "verify was cancelled."])
        assert text.endswith(" |\n\n### Failures\n\n- build failed.\n- verify was cancelled.\n")

    def test_a_text_without_failures_has_no_failures_heading(self) -> None:
        text = self._module().ReleaseSummary(*self._arguments()).text([], [])
        assert text.startswith("## Release v1.2.3\n")
        assert "### Failures" not in text

    def test_a_run_writes_the_summary_to_stdout_and_appends_it_to_the_step_summary(self, tmp_path: Path) -> None:
        step_summary = tmp_path / "step.md"
        step_summary.write_text("Earlier.\n", encoding="utf-8")
        needs = {
            "publish-release": {"result": "success", "outputs": {}},
            "publish-pypi": {"result": "success", "outputs": {"state": "already-published"}},
            "publish-tap": {"result": "failure", "outputs": {}},
            "publish-winget": {"result": "skipped", "outputs": {}},
            "publish-scoop": {"result": "success", "outputs": {"state": "not-configured"}},
        }
        jobs_file = self._jobs_file(tmp_path, [{"name": "verify", "conclusion": "success", "steps": []}])
        result = self._run(
            self._variables(
                HSCAFFOLD_NEEDS=json.dumps(needs, indent=2),
                HSCAFFOLD_RUN_JOBS=str(jobs_file),
                HSCAFFOLD_TAP_REPOSITORY=self.DESTINATIONS["homebrew"],
                HSCAFFOLD_WINGET_REPOSITORY=self.DESTINATIONS["winget"],
                HSCAFFOLD_SCOOP_REPOSITORY=self.DESTINATIONS["scoop"],
                GITHUB_SERVER_URL=self.SERVER,
                GITHUB_STEP_SUMMARY=str(step_summary),
            )
        )
        assert result.returncode == 0, result.stderr
        assert step_summary.read_text(encoding="utf-8") == "Earlier.\n" + result.stdout
        assert result.stdout.startswith(f"## Release v1.2.3\n\n{self.PUBLISHED}\n")
        assert "### Failures" not in result.stdout
        rows = self._rows(result.stdout)
        assert {label: state for label, (_, state) in rows.items()} == {
            "GitHub release": "published",
            "PyPI": "already-published",
            "Homebrew tap": "failed",
            "winget": "not-run",
            "Scoop": "not-configured",
            "install.sh": "published",
            "install.ps1": "published",
        }
        assert rows["Homebrew tap"][0] == "brew install gpbcom/tap/hscaffold"
        assert rows["winget"][0] == "winget install --id Gpbcom.HarnessScaffold --version 1.2.3"
        assert "https://github.com/gpbcom/scoop-bucket;" in rows["Scoop"][0]

    def test_a_run_with_no_destination_no_needs_and_no_step_summary_succeeds(self) -> None:
        result = self._run(self._variables())
        assert result.returncode == 0, result.stderr
        rows = self._rows(result.stdout)
        assert rows["GitHub release"] == (
            "https://github.com/gpbcom/harness-scaffold/releases/tag/v1.2.3",
            "not-run",
        )
        assert [rows[label][0] for label in ("Homebrew tap", "winget", "Scoop")] == ["not configured"] * 3
        assert "### Failures" not in result.stdout

    @pytest.mark.parametrize(
        ("value", "sentence"),
        [("true", PUBLISHED), (" TRUE ", PUBLISHED), ("false", DRY_RUN), ("yes", DRY_RUN), ("", DRY_RUN)],
    )
    def test_a_run_publishes_only_when_told_true(self, value: str, sentence: str) -> None:
        result = self._run(self._variables(HSCAFFOLD_PUBLISH=value))
        assert result.returncode == 0, result.stderr
        assert result.stdout.split("\n")[2] == sentence

    def test_an_empty_version_is_shown_as_unknown(self) -> None:
        result = self._run(self._variables(HSCAFFOLD_RELEASE_VERSION=""))
        assert result.returncode == 0, result.stderr
        assert result.stdout.startswith("## Release vunknown\n")

    def test_the_failed_jobs_of_the_run_are_listed(self, tmp_path: Path) -> None:
        jobs_file = self._jobs_file(
            tmp_path,
            [
                {
                    "name": "binaries / Binary · windows-latest",
                    "conclusion": "failure",
                    "steps": [{"name": "Freeze", "conclusion": "failure"}],
                },
                {"name": "summary", "conclusion": None, "steps": [{"name": "Write", "conclusion": None}]},
                {"name": "verify", "conclusion": "cancelled", "steps": []},
            ],
        )
        result = self._run(self._variables(HSCAFFOLD_RUN_JOBS=str(jobs_file)))
        assert result.returncode == 0, result.stderr
        assert result.stdout.endswith(
            "### Failures\n\n- binaries / Binary · windows-latest failed at the step Freeze.\n- verify was cancelled.\n"
        )

    def test_a_missing_jobs_file_means_no_failures(self, tmp_path: Path) -> None:
        result = self._run(self._variables(HSCAFFOLD_RUN_JOBS=str(tmp_path / "absent.jsonl")))
        assert result.returncode == 0, result.stderr
        assert "### Failures" not in result.stdout

    def test_needs_that_are_not_json_are_refused(self) -> None:
        result = self._run(self._variables(HSCAFFOLD_NEEDS="{not json"))
        assert result.returncode == 1
        assert self.UNREADABLE + "\n" in result.stdout + result.stderr
        assert "## Release" not in result.stdout

    def test_a_jobs_file_that_is_not_json_is_refused(self, tmp_path: Path) -> None:
        jobs_file = tmp_path / "jobs.jsonl"
        jobs_file.write_text('{"name": "verify", "conclusion": "success", "steps": []}\n{not json\n', encoding="utf-8")
        result = self._run(self._variables(HSCAFFOLD_RUN_JOBS=str(jobs_file)))
        assert result.returncode == 1
        assert self.UNREADABLE + "\n" in result.stdout + result.stderr
        assert "## Release" not in result.stdout

    @pytest.mark.parametrize("needs", ["", "{not json"], ids=["readable", "unreadable"])
    def test_a_token_of_the_environment_never_appears_in_the_output(self, needs: str, tmp_path: Path) -> None:
        tokens = {
            f"HSCAFFOLD_{name}_TOKEN": f"ghp_{name}0123456789abcdefSECRET"
            for name in ("PYPI", "TAP", "WINGET", "SCOOP", "GITHUB")
        }
        step_summary = tmp_path / "step.md"
        result = self._run(self._variables(HSCAFFOLD_NEEDS=needs, GITHUB_STEP_SUMMARY=str(step_summary), **tokens))
        assert result.returncode == (1 if needs else 0), result.stderr
        written = step_summary.read_text(encoding="utf-8") if step_summary.exists() else ""
        for token in tokens.values():
            assert token not in result.stdout + result.stderr + written
