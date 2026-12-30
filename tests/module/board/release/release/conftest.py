from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence

import pytest

from hscaffold.model.extension.pack.ci.step.step import CiStep
from tests.module.board.release.definition.listing.helpers import HARNESS_YAML, a_project, write_page
from tests.module.board.release.sample_release import SampleRelease
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.generation.pipeline.step_pack import StepPack
from tests.module.setup.init.summary.stand_in_pack_set import StandInPackSet


@pytest.fixture
def git() -> Callable[..., str]:
    def run(cwd: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    return run


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """The sample repository: no remote, so the development branch is not pushed."""
    return SampleRelease().create(tmp_path)


@pytest.fixture
def pushed_project(project: Path, tmp_path: Path, git: Callable[..., str]) -> Path:
    """The sample repository with a bare remote that holds ``develop``."""
    remote = tmp_path / "remote.git"
    git(tmp_path, "init", "-q", "--bare", str(remote))
    git(project, "remote", "add", "origin", str(remote))
    git(project, "push", "-q", "origin", "develop")
    return project


@pytest.fixture
def state(git: Callable[..., str]) -> Callable[[Path], Dict[str, str]]:
    """What a release must never change: the tags, the branches and the head of every branch."""

    def read(root: Path) -> Dict[str, str]:
        return {
            "tags": git(root, "tag"),
            "branches": git(root, "branch", "--format=%(refname:short) %(objectname)"),
            "log": git(root, "log", "--all", "--format=%H"),
        }

    return read


@pytest.fixture
def files() -> Callable[[Path], Dict[str, bytes]]:
    def snapshot(root: Path) -> Dict[str, bytes]:
        return {
            str(path.relative_to(root)): path.read_bytes()
            for path in sorted(root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(root).parts
        }

    return snapshot


@pytest.fixture
def packs_of() -> Callable[[str], StandInPackSet]:
    """A pack set of one pack, whose second step runs the given Python code."""

    def make(code: str) -> StandInPackSet:
        steps = [
            CiStep(name="lint", arguments=[sys.executable, "-c", "pass"]),
            CiStep(name="tests", arguments=[sys.executable, "-c", code]),
        ]
        return StandInPackSet([StepPack("python", steps)])

    return make


@pytest.fixture
def passing(packs_of: Callable[[str], StandInPackSet]) -> StandInPackSet:
    return packs_of("print('ok')")


@pytest.fixture
def failing(packs_of: Callable[[str], StandInPackSet]) -> StandInPackSet:
    return packs_of("raise SystemExit(1)")


@pytest.fixture
def probe_of() -> Callable[..., TtyProbe]:
    """A real probe over in-memory streams, with the answers typed and more environment variables when given."""

    def make(answers: str = "", interactive: bool = True, extra: Optional[Dict[str, str]] = None) -> TtyProbe:
        probe = TtyProbe(answers=answers, interactive=interactive)
        probe.environment = {**probe.environment, **(extra or {})}
        return probe

    return make


@pytest.fixture
def words() -> Callable[[TtyProbe], str]:
    def read(probe: TtyProbe) -> str:
        return " ".join(probe.output.getvalue().split())

    return read


@pytest.fixture
def released() -> List[str]:
    """The files a release of 1.2.0 writes, sorted."""
    base = "docs/releases/v1.2.0"
    return sorted(["CHANGELOG.md", f"{base}/RELEASE_NOTES.md", f"{base}/TEST_REPORT.md", f"{base}/tests/python.xml"])


@pytest.fixture
def team_of(git: Callable[..., str]) -> Callable[[Path, str], str]:
    """Name a team in ``harness.yaml`` on ``develop`` and set the Git user of the repository to the given email."""

    def name(root: Path, email: str) -> str:
        harness = root / "harness.yaml"
        harness.write_text(
            harness.read_text(encoding="utf-8") + "team:\n"
            "  people:\n"
            "    - {id: rita, name: Rita Moss, git-account: rita-moss, roles: [release-manager],"
            " email: rita@example.com}\n"
            "    - {id: ben, name: Ben Stone, git-account: ben-stone, roles: [developer], email: ben@example.com}\n"
            "  roles:\n"
            "    - {name: release-manager}\n"
            "    - {name: developer}\n"
            "  approvers:\n"
            "    plan: [release-manager]\n"
            "    push: [release-manager]\n"
            "    release: [release-manager]\n",
            encoding="utf-8",
        )
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "Name the team")
        git(root, "config", "user.email", email)
        return git(root, "rev-parse", "develop")

    return name


@pytest.fixture
def pushed_remote(git: Callable[..., str]) -> Callable[[Path], None]:
    """Push ``develop`` again, after the team was named."""

    def push(root: Path) -> None:
        git(root, "push", "-q", "origin", "develop")

    return push


@pytest.fixture
def defined_project(tmp_path: Path, git: Callable[..., str]) -> Callable[..., Path]:
    """A pushed repository with a roadmap, a releases page of the given rows and an image and a binary declared."""
    artefacts = (
        "release:\n  artefacts:\n"
        "    - {name: app, kind: image, image: demo, registry: registry.example, publish-to: registry.example,"
        " credential-key: registry-token}\n"
        "    - {name: tools, kind: binary, command: make, outputs: [dist/tools]}\n"
    )

    def make(rows: Sequence[str], merged: Sequence[str] = ()) -> Path:
        root = a_project(tmp_path, merged=merged)
        harness = HARNESS_YAML.split("release:\n")[0] + artefacts
        (root / "harness.yaml").write_text(harness, encoding="utf-8")
        write_page(root, rows)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "Define the releases")
        remote = tmp_path / "defined-remote.git"
        git(tmp_path, "init", "-q", "--bare", str(remote))
        git(root, "remote", "add", "origin", str(remote))
        git(root, "push", "-q", "origin", "develop")
        return root

    return make
