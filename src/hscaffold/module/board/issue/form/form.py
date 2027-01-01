from __future__ import annotations

# Standard library imports
import inspect
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import SETemplateVariableMissing
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.label.label import IssueLabels
from hscaffold.model.module.board.issue.report.report import IssueFormReport
from hscaffold.model.module.setup.generation.raw.file.file import RawFile


class IssueFormRender:
    """Render the issue forms of the configured Git host.

    Attributes:
        lookup (AdapterLookup): The adapters of the configuration.
        labels (IssueLabels): The labels and colours of the customer issues.
        logger (Logger): Logger instance.

    Notes:
        - A host differs only by its templates: the code has no branch on a host's name.
        - **Nothing is written, and no content of a file is logged**, only paths and counts.
        - A template that needs a value that is not set is skipped, with its reason, and never raises.
    """

    def __init__(
        self,
        lookup: Optional[AdapterLookup] = None,
        labels: Optional[IssueLabels] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer.

        Args:
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            labels (Optional[IssueLabels]): The labels, those of the catalogue when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.lookup = lookup if lookup else AdapterLookup()
        self.labels = labels if labels else IssueLabels.model_validate(AppConfigFile().section("board-issue"))
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _values(self, config: HarnessConfig, remote_hosts: Tuple[str, ...]) -> Dict[str, str]:
        """Give the fill values of the templates.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            remote_hosts (Tuple[str, ...]): The host names the adapter claims, the first being its public site.

        Returns:
            Dict[str, str]: The labels, the site, and the repository when it is set.

        Notes:
            - The site is ``git.site`` without its scheme, else the first host name of the adapter, if it has one.
            - A form that needs a repository that is not set is skipped by the caller, never given a guess.
        """
        values = {
            "bug-label": self.labels.label_of(CustomerIssueKind.BUG),
            "feature-label": self.labels.label_of(CustomerIssueKind.FEATURE),
            "approval-label": self.labels.approval_label,
        }
        site = config.git.site.split("://", 1)[-1].strip("/") if config.git.site else ""
        if not site and remote_hosts:
            site = remote_hosts[0]
            self.logger.debug("No git.site, using the host %s of the adapter.", site)
        if site:
            values["site"] = site
        if config.git.repository:
            values["repository"] = config.git.repository
        self.logger.debug("Filling the forms with %d values.", len(values))
        return values

    def _sources(
        self, folder: Path, files: List[Tuple[str, str, ManagedFileKind]]
    ) -> List[Tuple[str, str, ManagedFileKind]]:
        """Add the other files of the folder of each listed template.

        Args:
            folder (Path): The templates folder of the adapter.
            files (List[Tuple[str, str, ManagedFileKind]]): The path, template and kind of each listed form.

        Returns:
            List[Tuple[str, str, ManagedFileKind]]: The listed forms, then the added files, sorted by path.
        """
        sources = list(files)
        known = {template for _, template, _ in files}
        for path, template, kind in files:
            parent = PurePosixPath(template).parent
            for other in sorted((folder / parent).iterdir()):
                name = other.name
                relative = (parent / name).as_posix()
                if not other.is_file() or relative in known:
                    continue
                known.add(relative)
                target = (PurePosixPath(path).parent / name).as_posix()
                sources.append((target, relative, kind))
                self.logger.debug("Adding the template %s beside a listed one.", relative)
        return sorted(sources)

    def _collect(
        self, config: HarnessConfig
    ) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]], IssueFormReport]:
        """Render every form and build the report.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]], IssueFormReport]: The texts, the
            origins and the report.
        """
        adapter = self.lookup.git_host(config)
        files = adapter.issue_form_files()
        if not isinstance(files, list):
            self.logger.warning("The host %s gives no issue form: %s", adapter.ID, files.reason)
            return {}, {}, IssueFormReport(host=adapter.ID, degradation=files)
        folder = AppConfigFile().templates_of(Path(inspect.getfile(type(adapter))))
        listed = [(file.path, file.template, file.kind) for file in files]
        values = self._values(config, adapter.REMOTE_HOSTS)
        texts: Dict[str, str] = {}
        origins: Dict[str, Tuple[str, str, ManagedFileKind]] = {}
        skipped: Dict[str, str] = {}
        for path, template, kind in self._sources(folder, listed):
            try:
                text = TemplateRenderer().fill(folder / template, values)
            except SETemplateVariableMissing as error:
                skipped[path] = error.cause
                self.logger.warning("Skipped the form %s: %s", path, error.cause)
                continue
            texts[path] = TextFile().normalise(text.rstrip("\n") + "\n")
            origins[path] = (adapter.ID, template, kind)
            self.logger.debug("Rendered %s.", path)
        entries = [TextEntry(key=path, value=reason) for path, reason in skipped.items()]
        report = IssueFormReport(host=adapter.ID, paths=sorted(texts), skipped=entries)
        self.logger.info("Rendered %d issue forms of %s, skipped %d.", len(texts), adapter.ID, len(skipped))
        return texts, origins, report

    ############################
    # Publicly Exposed Methods #
    ############################

    def render(self, config: HarnessConfig) -> List[RawFile]:
        """Render the issue forms of the configured host.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            List[RawFile]: One per form rendered, sorted by path, its tool the Git host adapter's id. Empty when the
            host gives no issue form.
        """
        texts, origins, _ = self._collect(config)
        rendered: List[RawFile] = []
        for path in sorted(texts):
            tool, template, kind = origins[path]
            rendered.append(RawFile(path=path, text=texts[path], tool=tool, template=template, kind=kind))
        self.logger.debug("Gave %d rendered forms.", len(rendered))
        return rendered

    def report(self, config: HarnessConfig) -> IssueFormReport:
        """Report what rendering the issue forms gives.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            IssueFormReport: The host, the paths rendered, the paths skipped and the degradation, if any.
        """
        _, _, report = self._collect(config)
        self.logger.debug("Reported %d forms.", len(report.paths))
        return report
