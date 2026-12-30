from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from tests.contract.language.pack.fake.pack import FakeLanguagePack


class StandInPack(FakeLanguagePack):
    """The fake language pack, whose version and build steps are real ``python -c`` processes.

    The version step writes ``version.txt`` in its folder. The build step writes a minimal wheel at that version
    under ``dist/``. Each step appends a line to a log outside the project, and the build of a ``failing`` artefact
    exits with 1 once its line is written.
    """

    PATTERN: ClassVar[str] = "dist/*.whl"
    NONE: ClassVar[str] = "-"
    VERSION_CODE: ClassVar[str] = (
        "import pathlib, sys\n"
        "pathlib.Path('version.txt').write_text(sys.argv[1], encoding='utf-8')\n"
        "with open(sys.argv[2], 'a', encoding='utf-8') as log:\n"
        "    log.write(f'version {pathlib.Path.cwd().name}\\n')"
    )
    BUILD_CODE: ClassVar[str] = (
        "import pathlib, sys, zipfile\n"
        "name, log, failing, named, inside = sys.argv[1:]\n"
        "with open(log, 'a', encoding='utf-8') as stream:\n"
        "    stream.write(f'build {name}\\n')\n"
        "if failing == 'yes':\n"
        "    sys.exit(1)\n"
        "version = pathlib.Path('version.txt').read_text(encoding='utf-8')\n"
        "named = version if named == '-' else named\n"
        "inside = version if inside == '-' else inside\n"
        "pathlib.Path('dist').mkdir(exist_ok=True)\n"
        "with zipfile.ZipFile(f'dist/{name}-{named}-py3-none-any.whl', 'w') as wheel:\n"
        "    wheel.writestr(f'{name}-{version}.dist-info/METADATA', f'Name: {name}\\nVersion: {inside}\\n')"
    )

    def __init__(
        self,
        log: Path,
        failing: Sequence[str] = (),
        named_version: Optional[str] = None,
        metadata_version: Optional[str] = None,
    ) -> None:
        super().__init__()
        self.log = log
        self.failing = list(failing)
        self.named_version = named_version
        self.metadata_version = metadata_version

    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]:
        arguments = [sys.executable, "-c", self.VERSION_CODE, version, str(self.log)]
        return [CiStep(name="release-version", arguments=arguments, working_folder=folder) for folder in folders]

    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]:
        entries = config.release.artefacts if config.release else []
        return [
            ReleaseArtefact(
                name=entry.name,
                build=[
                    sys.executable,
                    "-c",
                    self.BUILD_CODE,
                    entry.name,
                    str(self.log),
                    "yes" if entry.name in self.failing else "no",
                    self.named_version or self.NONE,
                    self.metadata_version or self.NONE,
                ],
                working_folder=entry.folder,
                files=[self.PATTERN],
                publish_to=entry.publish_to,
            )
            for entry in entries
            if entry.kind is ArtefactKind.PACKAGE and entry.pack == self.describe().id
        ]

    def steps_run(self) -> List[str]:
        if not self.log.is_file():
            return []
        return self.log.read_text(encoding="utf-8").splitlines()
