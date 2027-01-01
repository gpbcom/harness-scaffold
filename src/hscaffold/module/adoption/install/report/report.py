from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.report.report import AdoptionReport
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.secret.secret import SecretText
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice
from hscaffold.module.adoption.install.exception import SEInstallReportError


class AdoptionReportFile:
    """The report of an adoption run, ``report.md`` for people and ``report.json`` for tools (E-F2-03).

    Attributes:
        FOLDER (ClassVar[str]): The folder of the two files, relative to the project root.
        MARKDOWN_NAME (ClassVar[str]): The name of the file for people.
        JSON_NAME (ClassVar[str]): The name of the file for tools.
        DIGEST_KEY (ClassVar[str]): The key whose values are digests, never checked as secrets.
        NONE_LINE (ClassVar[str]): The line of an empty section.
        root (Path): The project root.
        logger (Logger): The logger of the file.

    Notes:
        - **A report that holds a secret is never written** (REQ-T08-03).
    """

    FOLDER: ClassVar[str] = ".hscaffold/adoption"
    MARKDOWN_NAME: ClassVar[str] = "report.md"
    JSON_NAME: ClassVar[str] = "report.json"
    DIGEST_KEY: ClassVar[str] = "sha256"
    NONE_LINE: ClassVar[str] = "None."

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the report file of one project.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _texts(self, value: JsonValue) -> List[str]:
        """Collect every text of a dumped report, but its digests.

        Args:
            value (JsonValue): The dumped report, or a part of it.

        Returns:
            List[str]: The texts.

        Notes:
            - Runs for every event: the outcome is logged by ``write``.
        """
        if isinstance(value, str):
            return [value]
        items: List[JsonValue] = []
        if isinstance(value, dict):
            items = [item for key, item in value.items() if key != self.DIGEST_KEY]
        elif isinstance(value, list):
            items = value
        return [text for item in items for text in self._texts(item)]

    def _line(self, text: str) -> str:
        """Put a text on one line, so that it opens no heading of its own.

        Args:
            text (str): The text.

        Returns:
            str: The text with each run of whitespace as one space.
        """
        return " ".join(text.split())

    def _rule(self, rule: ExtractedRule) -> str:
        """Describe one rule with its status and its sources.

        Args:
            rule (ExtractedRule): The rule.

        Returns:
            str: The item of the list.
        """
        places = [f"{source.path}:{source.line_start}" if source.line_start else source.path for source in rule.sources]
        self.logger.debug("Described rule %s with %d sources.", rule.id, len(places))
        return f"{rule.id} ({rule.status.value}): {self._line(rule.statement)} Sources: {', '.join(places)}"

    def _clash(self, clash: NameClash) -> str:
        """Describe one name clash with its choice and what follows from it (BR-F2-07).

        Args:
            clash (NameClash): The clash.

        Returns:
            str: The item of the list, with the final name of a rename or the command an override hides.
        """
        item = f"{clash.path}: {clash.choice.value}"
        match clash.choice:
            case ClashChoice.RENAME:
                item += f", final name {clash.renamed_to}"
            case ClashChoice.OVERRIDE if clash.hidden_command:
                item += f", hides the harness command {self._line(clash.hidden_command)}"
        self.logger.debug("Described the clash of %s.", clash.path)
        return item

    def _section(self, title: str, items: List[str]) -> List[str]:
        """Build one section of the Markdown report.

        Args:
            title (str): The title of the section.
            items (List[str]): The items of its list.

        Returns:
            List[str]: The lines, ``NONE_LINE`` standing for an empty list.
        """
        lines = [f"- {item}" for item in items] if items else [self.NONE_LINE]
        self.logger.debug("Built the section %s of %d items.", title, len(items))
        return ["", f"## {title}", "", *lines]

    def _doctor(self, report: AdoptionReport) -> str:
        """Say in one word how the doctor ended.

        Args:
            report (AdoptionReport): The report.

        Returns:
            str: ``passed``, ``failed``, or ``not run``.
        """
        return "not run" if report.doctor is None else "passed" if report.doctor.passed else "failed"

    def _restore(self, written: List[Tuple[Path, Optional[bytes]]]) -> None:
        """Put each file back as it was before a failed write.

        Args:
            written (List[Tuple[Path, Optional[bytes]]]): Each file and its former content, ``None`` when it was
                absent.
        """
        for path, former in written:
            try:
                if former is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(former)
            except OSError as error:
                self.logger.warning("Could not restore %s: %s.", path.name, type(error).__name__)
        self.logger.debug("Restored %d report files.", len(written))

    ############################
    # Publicly Exposed Methods #
    ############################

    def markdown(self, report: AdoptionReport) -> str:
        """Build the report for people.

        Args:
            report (AdoptionReport): The report.

        Returns:
            str: The Markdown text, ending with a line break.
        """
        lines = [
            "# Adoption report",
            "",
            f"- Outcome: {report.outcome.value}",
            f"- Run: {report.run_id}",
            f"- Doctor: {self._doctor(report)}",
        ]
        if report.failure:
            lines.append(f"- Failure: {self._line(report.failure)}")
        statements = {rule.id: self._line(rule.statement) for rule in report.rules}
        doctor = report.doctor
        lines += self._section("Rules", [self._rule(rule) for rule in report.rules])
        lines += self._section(
            "By source",
            [f"{entry.key}: {entry.count}" for entry in sorted(report.counts.by_origin, key=lambda item: item.key)],
        )
        lines += self._section(
            "Unenforced", [f"{identifier} {statements.get(identifier, '')}".strip() for identifier in report.unenforced]
        )
        lines += self._section("Backups", [f"{item.original}: copy in {item.backup}" for item in report.backups])
        lines += self._section("Installed", report.installed)
        lines += self._section("Team-owned", report.team_owned)
        lines += self._section("Clashes", [self._clash(clash) for clash in report.clashes])
        lines += self._section("Not read", [f"{gap.subject}: {self._line(gap.reason)}" for gap in report.not_read])
        lines += self._section(
            "Doctor",
            (
                [self._doctor(report), *[self._line(item) for item in doctor.failing]]
                if doctor
                else [self._doctor(report)]
            ),
        )
        self.logger.debug("Built the Markdown report of %d rules.", len(report.rules))
        return "\n".join(lines) + "\n"

    def json(self, report: AdoptionReport) -> str:
        """Build the report for tools.

        Args:
            report (AdoptionReport): The report.

        Returns:
            str: The JSON text with kebab-case keys, ending with a line break.
        """
        return report.model_dump_json(by_alias=True, indent=2) + "\n"

    def write(self, report: AdoptionReport) -> List[str]:
        """Write both files of the report.

        Args:
            report (AdoptionReport): The report.

        Returns:
            List[str]: The paths written, relative to the project root, with ``/``, the Markdown first.

        Raises:
            SEInstallReportError: If a text holds a secret or a file cannot be written. Neither file is then written.
        """
        checker = SecretText()
        if any(checker.holds_secret(text) for text in self._texts(report.model_dump(mode="json", by_alias=True))):
            self.logger.error("Refused to write an adoption report that holds a secret.")
            raise SEInstallReportError(
                "The adoption report holds a secret, so no report was written.",
                "Remove the secret from the project files, then run the adoption again.",
            )
        contents = {
            f"{self.FOLDER}/{self.MARKDOWN_NAME}": self.markdown(report),
            f"{self.FOLDER}/{self.JSON_NAME}": self.json(report),
        }
        written: List[Tuple[Path, Optional[bytes]]] = []
        try:
            (self.root / self.FOLDER).mkdir(parents=True, exist_ok=True)
            for name, content in contents.items():
                path = self.root / name
                written.append((path, path.read_bytes() if path.exists() else None))
                path.write_text(content, encoding="utf-8", newline="\n")
        except OSError as error:
            self._restore(written)
            self.logger.error("Could not write the adoption report: %s.", type(error).__name__)
            raise SEInstallReportError(
                f"The adoption report cannot be written in {self.FOLDER}.",
                "Check the permissions of the folder, then run the adoption again.",
            ) from error
        self.logger.info("Wrote the adoption report of run %s.", report.run_id)
        return list(contents)

    def read(self) -> Optional[AdoptionReport]:
        """Read the report of ``report.json``.

        Returns:
            Optional[AdoptionReport]: The report, ``None`` when the file is absent.

        Raises:
            SEInstallReportError: If the file cannot be read or is no valid report.
        """
        name = f"{self.FOLDER}/{self.JSON_NAME}"
        try:
            report = AdoptionReport.model_validate_json((self.root / name).read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.logger.debug("There is no adoption report to read.")
            return None
        except (OSError, ValueError, SEInvalidModelException) as error:
            self.logger.error("Could not read the adoption report: %s.", type(error).__name__)
            raise SEInstallReportError(
                f"The adoption report {name} cannot be read.",
                "Delete the file, then run the adoption again.",
            ) from error
        self.logger.info("Read the adoption report of run %s.", report.run_id)
        return report
