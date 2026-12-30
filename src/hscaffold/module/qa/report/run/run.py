from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, Optional, Sequence, cast

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.module.qa.bug.filing.summary.summary import FilingSummary
from hscaffold.model.module.qa.enums import ContractName, ReleaseStatus
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.bug.filing.filing import BugFiling
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.bug.sink.file.file import FileBugSink
from hscaffold.module.qa.bug.sink.sink import BugSink
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid, SEQaContractUnreadable
from hscaffold.module.qa.report.exception import SEReportVerdictUnreadable
from hscaffold.module.qa.report.file.file import RunReportFile
from hscaffold.module.qa.report.text.text import RunReportText
from hscaffold.module.qa.verdict.store.store import VerdictStore


class QaReportRun(AsyncRunnable):
    """Reports one recorded run: files its findings and writes ``REPORT.md`` (UC-F8-05, S-F8-01).

    Attributes:
        folder (Path): The run folder, which holds ``verdicts.json``.
        ledger_folder (Path): The folder of the bug ledger.
        findings (Sequence[Dict[str, JsonValue]]): The raw findings of the run.
        adapter (Optional[ProjectToolAdapter]): The project-management adapter, if any.
        dry_run (bool): Whether the tool is never called and no ledger file is written.
        new_items_max (Optional[int]): The most new items to file, the filing's default when ``None``.
        known_ids (Optional[Sequence[str]]): The specification IDs that exist, when they are checked.
        verdict (Optional[RunVerdict]): The verdict, once initialised.
        sink (Optional[BugSink]): Where the findings are filed, once initialised.
        summary (Optional[FilingSummary]): What the filing did, ``None`` when nothing was filed.
        text (str): The report, once run.
        report_path (Optional[Path]): The written report file, once run.
        logger (Logger): Logger instance.

    Notes:
        - **Never logs a finding's text**, only the run, counts and paths.
    """

    def __init__(
        self,
        folder: Path,
        ledger_folder: Path,
        findings: Sequence[Dict[str, JsonValue]],
        adapter: Optional[ProjectToolAdapter] = None,
        dry_run: bool = False,
        new_items_max: Optional[int] = None,
        known_ids: Optional[Sequence[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run.

        Args:
            folder (Path): The run folder, which holds ``verdicts.json``.
            ledger_folder (Path): The folder of the bug ledger.
            findings (Sequence[Dict[str, JsonValue]]): The raw findings of the run.
            adapter (Optional[ProjectToolAdapter]): The project-management adapter, none by default.
            dry_run (bool): Whether to file in the file sink and write no ledger file.
            new_items_max (Optional[int]): The most new items to file, the filing's default when ``None``.
            known_ids (Optional[Sequence[str]]): The specification IDs that exist, not checked by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.folder = folder
        self.ledger_folder = ledger_folder
        self.findings = findings
        self.adapter = adapter
        self.dry_run = dry_run
        self.new_items_max = new_items_max
        self.known_ids = known_ids
        self.verdict: Optional[RunVerdict] = None
        self.sink: Optional[BugSink] = None
        self.summary: Optional[FilingSummary] = None
        self.text = ""
        self.report_path: Optional[Path] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_verdict(self) -> RunVerdict:
        """Read the verdict file of the run folder.

        Returns:
            RunVerdict: The validated verdict.

        Raises:
            SEReportVerdictUnreadable: If the file is missing, unreadable or refused.
        """
        path = self.folder / VerdictStore.FILE_NAME
        try:
            loaded = FleetContract(ContractName.VERDICT).read(path)
        except (SEQaContractUnreadable, SEQaContractInvalid) as error:
            self.logger.error("The verdict %s cannot be used: %s.", path, type(error).__name__)
            raise SEReportVerdictUnreadable(
                f"Cannot report the run from {path} ({type(error).__name__}).",
                "Judge the run to write its verdict, then run the report again.",
            ) from error
        self.logger.debug("Read the verdict %s.", path)
        return cast(RunVerdict, loaded)

    def _choose_sink(self) -> BugSink:
        """Choose the file sink for a dry run or without a tool, else the tool sink.

        Returns:
            BugSink: The sink to file through.
        """
        sink: BugSink
        if self.dry_run or self.adapter is None or self.adapter.ID == NoToolAdapter.ID:
            sink = FileBugSink(self.folder / FileBugSink.FOLDER)
        else:
            sink = ToolBugSink(self.adapter)
        self.logger.debug("Chose the sink %s.", type(sink).__name__)
        return sink

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Read the verdict and choose the sink.

        Raises:
            SEReportVerdictUnreadable: If ``verdicts.json`` is missing, unreadable or refused.
        """
        self.verdict = self._read_verdict()
        self.sink = self._choose_sink()
        self.logger.debug("Initialised the report of the run %s.", self.verdict.run_id)

    async def run(self) -> None:
        """File the findings, unless the run was aborted, then write the report.

        Raises:
            SEBugToolUnauthorized: If the tool refuses the credential.
            SEReportUnwritable: If the report cannot be written.
        """
        assert self.verdict is not None
        assert self.sink is not None
        match self.verdict.release_status:
            case ReleaseStatus.ABORTED:
                self.logger.info("The run %s is aborted: nothing is filed.", self.verdict.run_id)
            case _:
                filing = BugFiling(
                    self.sink,
                    BugLedger(self.ledger_folder),
                    self.folder,
                    new_items_max=self.new_items_max,
                    known_ids=self.known_ids,
                    dry_run=self.dry_run,
                )
                self.logger.debug("Filing the findings off the event loop.")
                self.summary = await asyncio.to_thread(filing.file, self.findings)
                self.logger.info("Filed %d new items of the run %s.", self.summary.filed_count, self.verdict.run_id)
        report = RunReportFile(self.folder)
        self.text = RunReportText().render(self.verdict, self.summary, report.path().as_posix())
        self.report_path = report.write(self.text)
        self.logger.info("Reported the run %s in %s.", self.verdict.run_id, self.report_path)

    async def close(self) -> None:
        """Release nothing, as the run holds no resource, and stay safe after a failed ``initialize``."""
        self.logger.debug("Closed the report run.")
