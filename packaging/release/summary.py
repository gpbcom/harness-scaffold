from __future__ import annotations

# Standard library imports
import json
import logging
import os
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.packaging.release.state.exception import SEInvalidChannelStateException
from hscaffold.model.core.packaging.release.state.state import ChannelState


class ReleaseSummary:
    """Summary of one run of the release pipeline: how each channel installs the version, and what failed.

    Attributes:
        CHANNELS (Tuple[str, ...]): Channels of a release, in the order of the table.
        LABELS (Dict[str, str]): Name shown for each channel.
        JOBS (Dict[str, str]): Job that publishes each channel.
        IDENTIFIER (str): Identifier of the winget package.
        NOT_CONFIGURED (str): Text of a channel that has no destination.
        version (str): Version released.
        publish (bool): Whether the run publishes.
        server_url (str): Address of the server, without its trailing slash.
        repository (str): Repository released, as ``owner/name``.
        destinations (Dict[str, str]): Repository of ``homebrew``, ``winget`` and ``scoop``, as ``owner/name``.
        logger (Logger): Logger of the summary.

    Notes:
        - This file runs with the project (``uv run --locked --no-dev python packaging/release/summary.py``), and is
          never imported as a package.
        - No credential is read or written: only the variables of the version, the repositories and the jobs are read.
    """

    CHANNELS: ClassVar[Tuple[str, ...]] = (
        "github-release",
        "pypi",
        "homebrew",
        "winget",
        "scoop",
        "install-shell",
        "install-powershell",
    )
    LABELS: ClassVar[Dict[str, str]] = {
        "github-release": "GitHub release",
        "pypi": "PyPI",
        "homebrew": "Homebrew tap",
        "winget": "winget",
        "scoop": "Scoop",
        "install-shell": "install.sh",
        "install-powershell": "install.ps1",
    }
    JOBS: ClassVar[Dict[str, str]] = {
        "github-release": "publish-release",
        "pypi": "publish-pypi",
        "homebrew": "publish-tap",
        "winget": "publish-winget",
        "scoop": "publish-scoop",
        "install-shell": "publish-release",
        "install-powershell": "publish-release",
    }
    IDENTIFIER: ClassVar[str] = "Gpbcom.HarnessScaffold"
    NOT_CONFIGURED: ClassVar[str] = "not configured"

    def __init__(
        self,
        version: str,
        publish: bool,
        server_url: str,
        repository: str,
        destinations: Dict[str, str],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the summary of one run.

        Args:
            version (str): Version released.
            publish (bool): Whether the run publishes.
            server_url (str): Address of the server.
            repository (str): Repository released, as ``owner/name``.
            destinations (Dict[str, str]): Destination of each channel that has one.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.version = version
        self.publish = publish
        self.server_url = server_url.rstrip("/")
        self.repository = repository
        self.destinations = destinations
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _needs(self, document: str) -> Tuple[Dict[str, str], Dict[str, str]]:
        """Read the jobs the summary waited for.

        Args:
            document (str): JSON object of job id to its result and outputs, empty for none.

        Returns:
            Tuple[Dict[str, str], Dict[str, str]]: The result of each job, and its ``state`` output.

        Raises:
            ValueError: When the document is not JSON.
        """
        needs = json.loads(document) if document else {}
        results = {job: need.get("result") or "" for job, need in needs.items()}
        outputs = {job: (need.get("outputs") or {}).get("state") or "" for job, need in needs.items()}
        self.logger.debug("Read the results of %d jobs.", len(results))
        return results, outputs

    def _run_jobs(self, location: str) -> List[Tuple[str, str, List[Tuple[str, str]]]]:
        """Read the jobs of the run from their JSON-lines file.

        Args:
            location (str): Path of the file, empty for none.

        Returns:
            List[Tuple[str, str, List[Tuple[str, str]]]]: Name, conclusion and steps of each job.

        Raises:
            ValueError: When a line is not JSON.
            OSError: When the file exists and cannot be read.
        """
        if not location or not Path(location).exists():
            self.logger.debug("No file of the jobs of the run.")
            return []
        jobs = []
        for line in Path(location).read_text(encoding="utf-8").split("\n"):
            if not line.strip():
                continue
            job = json.loads(line)
            steps = [(step["name"], step.get("conclusion") or "") for step in job.get("steps") or []]
            jobs.append((job["name"], job.get("conclusion") or "", steps))
        self.logger.debug("Read %d jobs of the run.", len(jobs))
        return jobs

    ############################
    # Publicly Exposed Methods #
    ############################

    def install(self, channel: str) -> str:
        """Give the address or the command that installs the version from a channel.

        Args:
            channel (str): One of ``CHANNELS``.

        Returns:
            str: The address or the command, or ``NOT_CONFIGURED`` when the channel has no destination.

        Raises:
            ValueError: When the channel is unknown.
        """
        release = f"{self.server_url}/{self.repository}"
        scripts = f"{release}/raw/v{self.version}/packaging/install"
        destination = self.destinations.get(channel, "")
        self.logger.debug("Writing how %s installs.", channel)
        match channel:
            case "github-release":
                return f"{release}/releases/tag/v{self.version}"
            case "pypi":
                return f"uv tool install harness-scaffold=={self.version}"
            case "homebrew":
                if not destination:
                    return self.NOT_CONFIGURED
                owner, _, name = destination.partition("/")
                return f"brew install {owner}/{name.removeprefix('homebrew-')}/hscaffold"
            case "winget":
                if not destination:
                    return self.NOT_CONFIGURED
                return f"winget install --id {self.IDENTIFIER} --version {self.version}"
            case "scoop":
                if not destination:
                    return self.NOT_CONFIGURED
                return f"scoop bucket add hscaffold {self.server_url}/{destination}; scoop install hscaffold/hscaffold"
            case "install-shell":
                return f"curl -fsSL {scripts}/install.sh | HSCAFFOLD_VERSION={self.version} sh"
            case "install-powershell":
                return f"$env:HSCAFFOLD_VERSION = '{self.version}'; irm {scripts}/install.ps1 | iex"
            case _:
                self.logger.error("Unknown channel: %r.", channel)
                raise ValueError(f"Unknown channel: {channel!r}.")

    def states(self, results: Dict[str, str], outputs: Dict[str, str]) -> List[ChannelState]:
        """Give the state of each channel from the job that publishes it.

        Args:
            results (Dict[str, str]): Result of each job, by job id.
            outputs (Dict[str, str]): ``state`` output of each job, by job id.

        Returns:
            List[ChannelState]: State of each channel, in the order of ``CHANNELS``.

        Raises:
            SEChannelStateInvalidState: When a ``state`` output is not a kebab-case word.
        """
        states: List[ChannelState] = []
        for channel in self.CHANNELS:
            job = self.JOBS[channel]
            result = results.get(job, "")
            if not self.publish:
                state = "dry-run"
            elif result == "success":
                state = outputs.get(job) or "published"
            elif result in ("failure", "cancelled"):
                state = "failed"
            else:
                state = "not-run"
            states.append(ChannelState(channel=channel, state=state))
        self.logger.debug("Found the states of %d channels.", len(states))
        return states

    def failures(self, jobs: List[Tuple[str, str, List[Tuple[str, str]]]]) -> List[str]:
        """Write one sentence for each job that failed or was cancelled.

        Args:
            jobs (List[Tuple[str, str, List[Tuple[str, str]]]]): Name, conclusion and steps of each job.

        Returns:
            List[str]: The sentences, in the order of the jobs.
        """
        sentences = []
        for job, conclusion, steps in jobs:
            if conclusion == "cancelled":
                sentences.append(f"{job} was cancelled.")
            elif conclusion == "failure":
                failed = [step for step, outcome in steps if outcome == "failure"]
                sentences.append(f"{job} failed at the step {failed[0]}." if failed else f"{job} failed.")
        self.logger.debug("Found %d failed or cancelled jobs.", len(sentences))
        return sentences

    def text(self, states: Sequence[ChannelState], failures: List[str]) -> str:
        """Write the summary in Markdown.

        Args:
            states (Sequence[ChannelState]): State of each channel, a missing one shown as ``not-run``.
            failures (List[str]): Sentences of the failed jobs.

        Returns:
            str: The summary, ending with one newline.
        """
        sentence = (
            "This run published the release."
            if self.publish
            else "Dry run: this run built and verified every channel, and published nothing."
        )
        lines = [
            f"## Release v{self.version}",
            "",
            sentence,
            "",
            "| Channel | Install | State |",
            "| --- | --- | --- |",
        ]
        found = {state.channel: state.state for state in states}
        for channel in self.CHANNELS:
            command = self.install(channel).replace("|", "\\|")
            lines.append(f"| {self.LABELS[channel]} | {command} | {found.get(channel, 'not-run')} |")
        if failures:
            lines.extend(["", "### Failures", ""])
            lines.extend(f"- {failure}" for failure in failures)
        self.logger.debug("Wrote a summary of %d lines.", len(lines))
        return "\n".join(lines) + "\n"

    @staticmethod
    def main() -> int:
        """Write the summary of the run that the environment describes.

        Returns:
            int: 0 when the summary is written, 1 when the jobs of the run cannot be read.

        Notes:
            - The logs go to the standard error, so the standard output holds the summary alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        summary = ReleaseSummary(
            os.environ.get("HSCAFFOLD_RELEASE_VERSION") or "unknown",
            os.environ.get("HSCAFFOLD_PUBLISH", "").strip().lower() == "true",
            os.environ.get("GITHUB_SERVER_URL") or "https://github.com",
            os.environ.get("GITHUB_REPOSITORY", ""),
            {
                "homebrew": os.environ.get("HSCAFFOLD_TAP_REPOSITORY", ""),
                "winget": os.environ.get("HSCAFFOLD_WINGET_REPOSITORY", ""),
                "scoop": os.environ.get("HSCAFFOLD_SCOOP_REPOSITORY", ""),
            },
        )
        try:
            results, outputs = summary._needs(os.environ.get("HSCAFFOLD_NEEDS", ""))
            jobs = summary._run_jobs(os.environ.get("HSCAFFOLD_RUN_JOBS", ""))
            states = summary.states(results, outputs)
        except (ValueError, KeyError, TypeError, AttributeError, OSError, SEInvalidChannelStateException) as error:
            summary.logger.error("The jobs of the run cannot be read: %s.", type(error).__name__)
            sys.stdout.write("The jobs of the run cannot be read.\n")
            return 1
        text = summary.text(states, summary.failures(jobs))
        sys.stdout.write(text)
        summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as step_summary:
                step_summary.write(text)
        summary.logger.info("Wrote the summary of version %s.", summary.version)
        return 0


if __name__ == "__main__":
    sys.exit(ReleaseSummary.main())
