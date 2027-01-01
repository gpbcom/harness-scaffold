from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer
from hscaffold.model.engine.managed.override.override import Override
from hscaffold.model.engine.managed.override.report import OverrideReport
from hscaffold.model.engine.managed.override.target.target import OverrideTarget


class CompanyOverrideFolder(OverrideFolder):
    """The project's overrides folder with the company's overrides folder under it.

    Attributes:
        company (OverrideFolder): The company's overrides folder.
        logger (Logger): The logger of the folder.

    Notes:
        - **This class only reads**: it never writes, moves or deletes a file.
        - **The content of an override is never logged**, only paths and type names.
        - A project override that replaces or merges three ways wins whole, and the company's is not merged.
        - A project override that extends is applied on top of the company's result.
        - An invalid override at either level skips the target.
    """

    def __init__(
        self,
        root: Path,
        company_folder: str,
        folder: Optional[str] = None,
        comment_styles: Optional[Mapping[str, CommentStyle]] = None,
        app_config: Optional[AppConfigFile] = None,
        team_owned: Optional[Iterable[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the overrides folders of a project and of its company.

        Args:
            root (Path): The root of the scope.
            company_folder (str): The company's overrides folder, a POSIX path relative to the root.
            folder (Optional[str]): The project's overrides folder relative to the root, the default one when empty.
            comment_styles (Optional[Mapping[str, CommentStyle]]): The styles of the language packs, by suffix.
            app_config (Optional[AppConfigFile]): The reader of ``app.yaml``, a new one by default.
            team_owned (Optional[Iterable[str]]): The team-owned paths of the scope, none by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        owned = tuple(team_owned or ())
        super().__init__(root, folder=folder, comment_styles=comment_styles, app_config=app_config, team_owned=owned)
        self.company = OverrideFolder(
            root, folder=company_folder, comment_styles=comment_styles, app_config=app_config, team_owned=owned
        )
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _layer(self, folder: OverrideFolder, target: str) -> OverrideLayer:
        """Describe the override file of a target that was read in a folder.

        Args:
            folder (OverrideFolder): The folder that holds the override.
            target (str): The target path.

        Returns:
            OverrideLayer: The path of the file relative to the root and the sha256 of its bytes.

        Raises:
            SEOverrideInvalid: If the file cannot be read.
        """
        file = folder.path / self._normalise(target)
        try:
            data = file.read_bytes()
        except OSError as error:
            self.logger.error("Cannot read the override of %s: %s.", target, type(error).__name__)
            raise SEOverrideInvalid(
                f"The override of {target} cannot be read.",
                "Check that the path of the override is a file that you may read.",
            ) from error
        self.logger.debug("Hashed the override of %s.", target)
        return OverrideLayer(
            path=file.relative_to(self.root).as_posix(), hash=f"sha256:{hashlib.sha256(data).hexdigest()}"
        )

    def _merge_target(self, target: str, rendered: str) -> Tuple[str, List[OverrideLayer]]:
        """Merge the company's and the project's overrides of one target.

        Args:
            target (str): The target path.
            rendered (str): The rendered text of the target.

        Returns:
            Tuple[str, List[OverrideLayer]]: The text to write and the merged override files, the company's first.

        Raises:
            SEOverrideInvalid: If an override of either level cannot be used.
        """
        project: Optional[Override] = self.read(target)
        company: Optional[Override] = self.company.read(target)
        if project is not None and project.mode != OverrideMode.EXTEND:
            self.logger.debug("The project's override of %s wins whole.", target)
            company = None
        text = rendered
        layers: List[OverrideLayer] = []
        if company is not None:
            text = self.company.merge_override(text, company)
            layers.append(self._layer(self.company, target))
        if project is not None:
            text = self.merge_override(text, project)
            layers.append(self._layer(self, target))
        return text, layers

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport:
        """Merge the company's overrides, then the project's, into a generation.

        Args:
            rendered (Mapping[str, str]): The rendered text of each generated target path.

        Returns:
            OverrideReport: The texts to write, the applied and skipped paths, the orphans of both folders and the
                override files merged into each target.
        """
        merged: Dict[str, str] = {}
        applied: List[str] = []
        skipped: Dict[str, str] = {}
        layers: Dict[str, List[OverrideLayer]] = {}
        for path in sorted(rendered):
            if self.is_neutral(path):
                merged[path] = rendered[path]
                continue
            try:
                text, found = self._merge_target(path, rendered[path])
            except SEOverrideInvalid as error:
                self.logger.warning("Skipped the override of %s: %s", path, error.cause)
                skipped[path] = error.cause
                continue
            merged[path] = text
            if found:
                applied.append(path)
                layers[path] = found
        orphans = sorted(set(self.orphans(rendered)) | set(self.company.orphans(rendered)))
        self.logger.info(
            "Merged overrides: %d applied, %d skipped, %d orphans.", len(applied), len(skipped), len(orphans)
        )
        return OverrideReport(
            merged=[TextEntry(key=path, value=text) for path, text in merged.items()],
            applied=applied,
            skipped=[TextEntry(key=path, value=cause) for path, cause in skipped.items()],
            orphans=orphans,
            layers=[OverrideTarget(path=path, layers=found) for path, found in layers.items()],
        )
