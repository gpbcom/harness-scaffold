from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.engine.managed.exception import (
    SEGenerationPackClash,
    SEGenerationPackFolderClash,
    SEGenerationPackOutsideFolders,
)
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.pack.ownership.ownership import PackOwnership


class PackClaim:
    """The check of the files several packs claim, run before a generation writes any of them.

    Attributes:
        logger (Logger): The logger of the check.

    Notes:
        - **Nothing is written when a check fails**, the check runs before the generation.
        - No content of a file is ever logged, only paths and counts.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create a pack claim.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_owners(self, owners: Sequence[PackOwnership]) -> None:
        """Refuse a pack listed twice and two packs whose folders overlap.

        Args:
            owners (Sequence[PackOwnership]): The folders of each pack.

        Raises:
            SEGenerationPackFolderClash: If a pack is listed twice or two packs overlap.
        """
        for index, first in enumerate(owners):
            for second in owners[index + 1 :]:
                if first.pack == second.pack:
                    self.logger.error("The pack %s is listed twice.", first.pack)
                    raise SEGenerationPackFolderClash(
                        f"The pack {first.pack!r} is listed twice.",
                        "List each language pack once.",
                    )
                folder = first.overlaps(second)
                if folder is not None:
                    self.logger.error("The packs %s and %s both own %s.", first.pack, second.pack, folder)
                    raise SEGenerationPackFolderClash(
                        f"The packs {first.pack!r} and {second.pack!r} both own the folder {folder!r}. "  # noqa: E501
                        "A folder belongs to one pack.",
                        "Give each pack its own folders.",
                    )
        self.logger.debug("Checked the folders of %d packs.", len(owners))

    def _check_clashes(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> None:
        """Refuse two files whose paths are equal once case-folded.

        Args:
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch.

        Raises:
            SEGenerationPackClash: If two files clash.
        """
        seen: Dict[str, ManagedFile] = {}
        for file, _content in files:
            key = file.path.casefold()
            first = seen.get(key)
            if first is None:
                seen[key] = file
                continue
            self.logger.error("The files %s and %s clash.", first.path, file.path)
            raise SEGenerationPackClash(
                f"The tools {first.tool!r} and {file.tool!r} both claim {first.path!r} and {file.path!r}. "  # noqa: E501
                "Two paths that differ only by case are one file on some systems.",
                "Keep one of the two files, or give each tool its own path.",
            )
        self.logger.debug("Checked %d files for clashes.", len(files))

    def _check_folders(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> None:
        """Refuse a pack's file outside the folders the pack owns.

        Args:
            owners (Sequence[PackOwnership]): The folders of each pack.
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch.

        Raises:
            SEGenerationPackOutsideFolders: If a pack's file is outside its folders.
        """
        by_pack = {owner.pack: owner for owner in owners}
        for file, _content in files:
            owner = by_pack.get(file.tool)
            if owner is None:
                self.logger.debug("The tool %s owns no folder.", file.tool)
                continue
            if not owner.owns(file.path):
                self.logger.error("The file %s is outside the folders of %s.", file.path, owner.pack)
                raise SEGenerationPackOutsideFolders(
                    f"The pack {owner.pack!r} writes {file.path!r} outside its folders {owner.folders!r}.",
                    "Move the file into the folders of the pack, or widen them.",
                )

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(
        self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]
    ) -> List[Tuple[ManagedFile, bytes]]:
        """Check the files several packs claim, before anything is written.

        Args:
            owners (Sequence[PackOwnership]): The folders of each pack, possibly none.
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch of files and their content.

        Returns:
            List[Tuple[ManagedFile, bytes]]: The same pairs, unchanged, sorted by path.

        Raises:
            SEGenerationPackFolderClash: If a pack is listed twice or two packs overlap.
            SEGenerationPackClash: If two files clash once case-folded.
            SEGenerationPackOutsideFolders: If a pack's file is outside its folders.
        """
        self._check_owners(owners)
        self._check_clashes(files)
        self._check_folders(owners, files)
        checked = sorted(files, key=lambda pair: pair[0].path)
        self.logger.info("Checked %d files of %d packs.", len(checked), len(owners))
        return checked

    def generate(
        self,
        generation: Generation,
        owners: Sequence[PackOwnership],
        files: Sequence[Tuple[ManagedFile, bytes]],
    ) -> Manifest:
        """Check the batch, then generate it.

        Args:
            generation (Generation): The generation that writes the files.
            owners (Sequence[PackOwnership]): The folders of each pack.
            files (Sequence[Tuple[ManagedFile, bytes]]): The batch of files and their content.

        Returns:
            Manifest: The manifest the generation wrote.

        Raises:
            SEGenerationPackFolderClash: If a pack is listed twice or two packs overlap.
            SEGenerationPackClash: If two files clash once case-folded.
            SEGenerationPackOutsideFolders: If a pack's file is outside its folders.
            SEGenerationFileUnwritable: If the generation cannot write.
        """
        checked = self.check(owners, files)
        manifest = generation.generate(checked)
        self.logger.info("Generated %d files of %d packs.", len(checked), len(owners))
        return manifest
