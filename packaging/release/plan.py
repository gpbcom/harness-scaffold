from __future__ import annotations

# Standard library imports
import logging
import os
import re
import sys
import tomllib
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple


class ReleasePlan:
    """Version a release run builds, whether the run publishes it, and where the site goes.

    Attributes:
        TAG (re.Pattern[str]): Pattern of a release tag, ``v<x.y.z>``, capturing its version.
        TEST_TAG (re.Pattern[str]): Pattern of a site test tag, ``v<x.y.z>-site-test.<n>``, capturing its version
            and its number.
        SITE_TARGETS (Tuple[str, ...]): Targets of the site, ``pages``, ``test`` and ``none``, in that order.
        PYPROJECT (str): Default path of the project file, relative to the working folder.
        EVENTS (Tuple[str, ...]): Events whose run may publish.
        event (str): Name of the event that started the run.
        ref_type (str): Type of the ref of the run, ``tag`` or ``branch``.
        ref_name (str): Short name of the ref of the run.
        dry_run (bool): Whether the run was asked to publish nothing.
        project_version (str): Version written in the project file.
        logger (Logger): Logger of the plan.

    Notes:
        - The release pipeline runs this file by path with ``uv run --no-project python``, so it uses the standard
          library only and is never imported as a package.
        - Only a release tag equal to the project version publishes. Any other ref, and a dry run, build and verify
          everything and publish nothing.
        - A site test tag equal to the project version publishes no channel: outside a dry run, of an event in
          ``EVENTS``, it publishes the site alone, to the test target.
        - The site target is ``pages`` for a run that publishes, ``test`` for such a site test tag and ``none`` for
          every other run.
    """

    TAG: ClassVar[re.Pattern[str]] = re.compile(r"^v(\d+\.\d+\.\d+)$")
    TEST_TAG: ClassVar[re.Pattern[str]] = re.compile(r"^v(\d+\.\d+\.\d+)-site-test\.(\d+)$")
    SITE_TARGETS: ClassVar[Tuple[str, ...]] = ("pages", "test", "none")
    PYPROJECT: ClassVar[str] = "pyproject.toml"
    EVENTS: ClassVar[Tuple[str, ...]] = ("push", "workflow_dispatch")

    def __init__(
        self,
        event: str,
        ref_type: str,
        ref_name: str,
        dry_run: bool,
        project_version: str,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the plan.

        Args:
            event (str): Name of the event that started the run.
            ref_type (str): Type of the ref of the run.
            ref_name (str): Short name of the ref of the run.
            dry_run (bool): Whether the run was asked to publish nothing.
            project_version (str): Version written in the project file.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.event = event
        self.ref_type = ref_type
        self.ref_name = ref_name
        self.dry_run = dry_run
        self.project_version = project_version
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @staticmethod
    def project_version(pyproject: Path) -> str:
        """Read the version of a project file.

        Args:
            pyproject (Path): Path of the project file.

        Returns:
            str: The ``[project].version`` of the file.

        Raises:
            FileNotFoundError: When the file does not exist.
            ValueError: When the file is not TOML or holds no string ``[project].version``.
        """
        logger = getLogger(__name__)
        if not pyproject.is_file():
            logger.error("The file %s does not exist.", pyproject)
            raise FileNotFoundError(f"The file {pyproject} does not exist.")
        try:
            with open(pyproject, "rb") as source:
                document = tomllib.load(source)
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
            logger.error("The file %s holds no project version.", pyproject)
            raise ValueError(f"The file {pyproject} holds no project version.") from error
        project = document.get("project")
        version = project.get("version") if isinstance(project, dict) else None
        if not isinstance(version, str):
            logger.error("The file %s holds no project version.", pyproject)
            raise ValueError(f"The file {pyproject} holds no project version.")
        logger.debug("Read version %s from %s.", version, pyproject)
        return version

    def release_tag(self) -> bool:
        """Tell whether the ref of the run is a release tag.

        Returns:
            bool: ``True`` for a tag named ``v<x.y.z>``.
        """
        return self.ref_type == "tag" and self.TAG.match(self.ref_name) is not None

    def test_tag(self) -> bool:
        """Tell whether the ref of the run is a site test tag.

        Returns:
            bool: ``True`` for a tag named ``v<x.y.z>-site-test.<n>``.
        """
        return self.ref_type == "tag" and self.TEST_TAG.match(self.ref_name) is not None

    def version(self) -> str:
        """Give the version the run builds.

        Returns:
            str: The project version, stripped.

        Raises:
            ValueError: When the project version is blank, or a release tag or a site test tag names another
                version.
        """
        version = self.project_version.strip()
        if not version:
            self.logger.error("The project version is blank.")
            raise ValueError("The project version is blank.")
        match = self.TAG.match(self.ref_name) or self.TEST_TAG.match(self.ref_name)
        if self.ref_type == "tag" and match is not None and match.group(1) != version:
            self.logger.error("The tag %s does not match the project version %s.", self.ref_name, self.project_version)
            raise ValueError(f"The tag {self.ref_name} does not match the project version {self.project_version}.")
        self.logger.debug("The run builds version %s.", version)
        return version

    def publish(self) -> bool:
        """Tell whether the run publishes what it builds.

        Returns:
            bool: ``True`` for a release tag, outside a dry run, of an event in ``EVENTS``.
        """
        return self.release_tag() and not self.dry_run and self.event in self.EVENTS

    def site_target(self) -> str:
        """Tell where the run publishes the site.

        Returns:
            str: ``pages`` for a run that publishes, ``test`` for a site test tag, outside a dry run, of an event in
                ``EVENTS``, and ``none`` otherwise.
        """
        pages, test, nowhere = self.SITE_TARGETS
        target = nowhere
        if self.publish():
            target = pages
        elif self.test_tag() and not self.dry_run and self.event in self.EVENTS:
            target = test
        self.logger.debug("The site target of the ref %s is %s.", self.ref_name, target)
        return target

    def reason(self) -> str:
        """Write the sentence that says what the run does.

        Returns:
            str: One sentence.

        Raises:
            ValueError: When ``version`` refuses the project version.
        """
        version = self.version()
        self.logger.debug("Explaining the plan of the ref %s.", self.ref_name)
        if self.publish():
            return f"The tag {self.ref_name} is a release tag: version {version} is built, verified and published."
        if self.test_tag() and not self.dry_run:
            return (
                f"The tag {self.ref_name} is a site test tag: "
                f"version {version} is built and verified, and only the site is published, to the test target."
            )
        if self.release_tag() and self.dry_run:
            return f"This run is a dry run: version {version} is built and verified, and nothing is published."
        return (
            f"The ref {self.ref_name} is not a release tag: "
            f"version {version} is built and verified, and nothing is published."
        )

    @staticmethod
    def main() -> int:
        """Plan the release run named by the environment and write the answer.

        Returns:
            int: 0 when the plan is written, 1 when the version cannot be used, 2 when a variable is missing.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
            - Nothing is written to ``GITHUB_OUTPUT`` when the run is refused.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        event = os.environ.get("GITHUB_EVENT_NAME", "")
        if not event:
            sys.stdout.write("GITHUB_EVENT_NAME is not set.\n")
            return 2
        ref_name = os.environ.get("GITHUB_REF_NAME", "")
        if not ref_name:
            sys.stdout.write("GITHUB_REF_NAME is not set.\n")
            return 2
        dry_run = os.environ.get("HSCAFFOLD_DRY_RUN", "").strip().lower() not in ("", "false")
        pyproject = Path(os.environ.get("HSCAFFOLD_PYPROJECT") or ReleasePlan.PYPROJECT)
        try:
            plan = ReleasePlan(
                event,
                os.environ.get("GITHUB_REF_TYPE", ""),
                ref_name,
                dry_run,
                ReleasePlan.project_version(pyproject),
            )
            version = plan.version()
        except (FileNotFoundError, ValueError) as error:
            sys.stdout.write(f"{error}\n")
            return 1
        sentence = plan.reason()
        sys.stdout.write(sentence + "\n")
        output_path = os.environ.get("GITHUB_OUTPUT")
        if output_path:
            with open(output_path, "a", encoding="utf-8") as output:
                publish = "true" if plan.publish() else "false"
                output.write(
                    f"version={version}\ntag=v{version}\npublish={publish}\nsite-target={plan.site_target()}\n"
                )
        summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as summary:
                summary.write(sentence + "\n")
        plan.logger.info("Wrote the plan of version %s.", version)
        return 0


if __name__ == "__main__":
    sys.exit(ReleasePlan.main())
