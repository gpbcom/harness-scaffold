from __future__ import annotations

# Standard library imports
from typing import List, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from tests.contract.language.pack.fake.pack import FakeLanguagePack


class StandInPack(FakeLanguagePack):
    """The fake language pack, which also releases: it writes its version and builds its packages."""

    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]:
        return [
            CiStep(name="release-version", arguments=["fake-version", version], working_folder=folder)
            for folder in folders
        ]

    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]:
        if config.release is None:
            return []
        return [
            ReleaseArtefact(name=entry.name, build=["fake-build"], working_folder=entry.folder, files=["out/*"])
            for entry in config.release.artefacts
            if entry.kind == ArtefactKind.PACKAGE and entry.pack == self.describe().id
        ]
