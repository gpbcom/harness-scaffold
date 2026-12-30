from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from tests.contract.language.pack.fake.pack import FakeLanguagePack


class PublishingPack(FakeLanguagePack):
    """The fake language pack, which also publishes each of its packages from a sub-folder of its own."""

    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]:
        if config.release is None:
            return []
        return [
            ReleaseArtefact(
                name=entry.name,
                build=["fake-build"],
                working_folder=f"{entry.folder}/work",
                files=["out/*"],
                publish=["fake-publish", entry.name],
                publish_to=entry.publish_to,
                credential_key=entry.credential_key,
            )
            for entry in config.release.artefacts
            if entry.kind == ArtefactKind.PACKAGE and entry.pack == self.describe().id
        ]
