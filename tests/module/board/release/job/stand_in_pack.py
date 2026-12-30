from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import ClassVar, List, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from tests.module.setup.init.summary.stand_in_pack import StandInPack as BarePack


class StandInPack(BarePack):
    """A pack whose packages are the ``dist/*.pkg`` files of their folder, published by a ``python -c`` copy.

    Its version and build steps, and every publication that succeeds, write to a log outside the project. A
    publication fails while the index folder holds ``.fail-<name>``.
    """

    PATTERN: ClassVar[str] = "dist/*.pkg"
    STEP_CODE: ClassVar[str] = "import sys\nopen(sys.argv[1], 'a', encoding='utf-8').write('step\\n')"
    PUBLISH_CODE: ClassVar[str] = (
        "import pathlib, shutil, sys\n"
        "index, log, name = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]\n"
        "if (index / f'.fail-{name}').exists():\n"
        "    sys.exit(1)\n"
        "for built in pathlib.Path('dist').glob('*.pkg'):\n"
        "    shutil.copyfile(built, index / built.name)\n"
        "open(log, 'a', encoding='utf-8').write(name + '\\n')"
    )

    def __init__(self, home: Path) -> None:
        super().__init__("python", ["default"], [])
        self.index = home / "index"
        self.step_log = home / "steps.log"
        self.publication_log = home / "publications.log"

    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]:
        arguments = [sys.executable, "-c", self.STEP_CODE, str(self.step_log)]
        return [CiStep(name="release-version", arguments=arguments, working_folder=folder) for folder in folders]

    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]:
        entries = config.release.artefacts if config.release else []
        return [
            ReleaseArtefact(
                name=entry.name,
                build=[sys.executable, "-c", self.STEP_CODE, str(self.step_log)],
                working_folder=entry.folder,
                files=[self.PATTERN],
                publish=[
                    sys.executable,
                    "-c",
                    self.PUBLISH_CODE,
                    str(self.index),
                    str(self.publication_log),
                    entry.name,
                ],
                publish_to=entry.publish_to,
                credential_key=entry.credential_key,
            )
            for entry in entries
            if entry.kind is ArtefactKind.PACKAGE and entry.pack == self.pack_id
        ]

    def publications(self) -> List[str]:
        if not self.publication_log.is_file():
            return []
        return self.publication_log.read_text(encoding="utf-8").splitlines()
