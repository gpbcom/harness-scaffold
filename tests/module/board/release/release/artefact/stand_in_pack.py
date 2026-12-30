from __future__ import annotations

# Standard library imports
import subprocess
import sys
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact
from tests.module.board.release.definition.listing.helpers import a_project, git, write_page
from tests.module.setup.generation.pipeline.step_pack import StepPack


class StandInPack(StepPack):
    """A Python-like pack that builds a real wheel at the version and publishes it into a local index folder.

    ``pypi`` is built at the root and ``cli`` in its own folder, both published to the index. ``sources`` is an
    archive with no ``publish-to``. Every build and publication that succeeds adds its artefact's name to a log
    outside the project.
    """

    PACKAGES: ClassVar[Tuple[Tuple[str, str], ...]] = (("pypi", "."), ("cli", "cli"))
    ROW: ClassVar[str] = "| 1.0.0 | First public release | P1 | {artefacts} |"
    VERSION_CODE: ClassVar[str] = (
        "from pathlib import Path\nPath('version.txt').write_text({version!r}, encoding='utf-8')"
    )
    BUILD_CODE: ClassVar[str] = (
        "import sys, zipfile\n"
        "from pathlib import Path\n"
        "if {fail!r}:\n"
        "    sys.exit(1)\n"
        "version = {forced!r} or Path('version.txt').read_text(encoding='utf-8')\n"
        "Path('dist').mkdir(exist_ok=True)\n"
        "with zipfile.ZipFile(f'dist/{name}-{{version}}-py3-none-any.whl', 'w') as wheel:\n"
        "    entry = zipfile.ZipInfo(f'{name}-{{version}}.dist-info/METADATA', (2020, 1, 1, 0, 0, 0))\n"
        "    wheel.writestr(entry, f'Metadata-Version: 2.1\\nName: {name}\\nVersion: {{version}}\\n\\n')\n"
        "with open({log!r}, 'a', encoding='utf-8') as log:\n"
        "    log.write('{name}\\n')"
    )
    PUBLISH_CODE: ClassVar[str] = (
        "import shutil, sys\n"
        "from pathlib import Path\n"
        "from urllib.parse import urlparse\n"
        "from urllib.request import url2pathname\n"
        "index = Path(url2pathname(urlparse({target!r}).path))\n"
        "index.mkdir(parents=True, exist_ok=True)\n"
        "if (index / '.fail-{name}').exists():\n"
        "    sys.exit(1)\n"
        "for wheel in Path('dist').glob('*.whl'):\n"
        "    shutil.copyfile(wheel, index / wheel.name)\n"
        "with open({log!r}, 'a', encoding='utf-8') as log:\n"
        "    log.write('{name}\\n')"
    )

    def __init__(
        self,
        home: Path,
        forced_version: Optional[str] = None,
        fail_build: bool = False,
        fail_suite: bool = False,
    ) -> None:
        code = "raise SystemExit(1)" if fail_suite else "pass"
        super().__init__("python", [CiStep(name="tests", arguments=[sys.executable, "-c", code])])
        self.home = home
        self.index = home / "index"
        self.build_log = home / "builds.log"
        self.publication_log = home / "publications.log"
        self.forced_version = forced_version
        self.fail_build = fail_build

    def _build_arguments(self, name: str) -> List[str]:
        code = self.BUILD_CODE.format(
            name=name, fail=self.fail_build, forced=self.forced_version, log=str(self.build_log)
        )
        return [sys.executable, "-c", code]

    def _lines(self, log: Path) -> List[str]:
        return log.read_text(encoding="utf-8").splitlines() if log.is_file() else []

    def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]:
        code = self.VERSION_CODE.format(version=version)
        return [
            CiStep(name="release-version", arguments=[sys.executable, "-c", code], working_folder=folder)
            for folder in folders
        ]

    def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]:
        entries = config.release.artefacts if config.release else []
        artefacts: List[ReleaseArtefact] = []
        for entry in entries:
            if entry.kind != ArtefactKind.PACKAGE or entry.pack != self.pack_id:
                continue
            publish: List[str] = []
            if entry.publish_to:
                code = self.PUBLISH_CODE.format(name=entry.name, target=entry.publish_to, log=str(self.publication_log))
                publish = [sys.executable, "-c", code]
            artefacts.append(
                ReleaseArtefact(
                    name=entry.name,
                    build=self._build_arguments(entry.name),
                    working_folder=entry.folder,
                    files=["dist/*.whl"],
                    publish=publish,
                    publish_to=entry.publish_to,
                    credential_key=entry.credential_key,
                )
            )
        return artefacts

    def builds(self) -> List[str]:
        return self._lines(self.build_log)

    def publications(self) -> List[str]:
        return self._lines(self.publication_log)

    def project(self, artefacts: str = "", declared: bool = True) -> Path:
        """The sample roadmap with P1 merged, whose release 1.0.0 is reached, with these artefacts or none."""
        root = a_project(self.home, merged=("T1.01", "T1.02"))
        harness = root / "harness.yaml"
        text = harness.read_text(encoding="utf-8").split("release:\n")[0]
        if declared:
            index = self.index.as_uri()
            text += (
                "release:\n  artefacts:\n"
                f"    - {{name: pypi, kind: package, pack: python, publish-to: '{index}',"
                " credential-key: pypi-token}\n"
                f"    - {{name: cli, kind: package, pack: python, folder: cli, publish-to: '{index}',"
                " credential-key: pypi-token}\n"
                "    - {name: sources, kind: archive, paths: [README.md]}\n"
            )
        harness.write_text(text, encoding="utf-8")
        (root / "README.md").write_text("# Demo\n", encoding="utf-8")
        (root / "cli").mkdir()
        (root / "cli" / "README.md").write_text("# Command line\n", encoding="utf-8")
        write_page(root, [self.ROW.format(artefacts=artefacts)])
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "Declare the releases")
        return root

    def prebuild(self, root: Path, version: str) -> None:
        """Do what the steps of the release workflow do before ``hscaffold release``, and forget that they ran."""
        for name, folder in self.PACKAGES:
            where = root / folder
            subprocess.run([sys.executable, "-c", self.VERSION_CODE.format(version=version)], cwd=where, check=True)
            subprocess.run(self._build_arguments(name), cwd=where, check=True)
        self.build_log.unlink()
