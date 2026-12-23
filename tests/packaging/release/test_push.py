from __future__ import annotations

import base64
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

import pytest


@pytest.mark.skipif(
    sys.platform == "win32" or shutil.which("git") is None or shutil.which("bash") is None,
    reason="the push script needs git and bash, outside Windows",
)
class TestChannelPush:
    SCRIPT = Path(__file__).resolve().parents[3] / "packaging" / "release" / "push.sh"
    TOKEN = "sekret-token-123"
    REPOSITORY = "acme/tap"
    VERSION = "1.2.3"
    FORMULA = b"class Hscaffold < Formula\nend\n"
    NOT_CONFIGURED = "No destination is configured: nothing is published."
    TIMEOUT_S = 60

    @staticmethod
    def git_environment(extra: Dict[str, str]) -> Dict[str, str]:
        environment = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        environment["GIT_CONFIG_GLOBAL"] = os.devnull
        environment["GIT_CONFIG_NOSYSTEM"] = "1"
        environment.update(extra)
        return environment

    def git(self, folder: Path, *arguments: str) -> str:
        identity = {
            "GIT_AUTHOR_NAME": "Setup",
            "GIT_AUTHOR_EMAIL": "setup@example.invalid",
            "GIT_COMMITTER_NAME": "Setup",
            "GIT_COMMITTER_EMAIL": "setup@example.invalid",
        }
        result = subprocess.run(
            ["git", *arguments],
            cwd=folder,
            env=self.git_environment(identity),
            capture_output=True,
            text=True,
            check=True,
            timeout=self.TIMEOUT_S,
        )
        return result.stdout.strip()

    def commits(self, bare: Path) -> int:
        return int(self.git(bare, "rev-list", "--count", "HEAD"))

    def fresh_clone(self, bare: Path, folder: Path) -> Path:
        self.git(bare.parent, "clone", "--quiet", str(bare), str(folder))
        return folder

    def push(self, root: Path, **overrides: Optional[str]) -> subprocess.CompletedProcess[str]:
        variables: Dict[str, Optional[str]] = {
            "GITHUB_SERVER_URL": f"file://{root / 'server'}",
            "REPOSITORY": self.REPOSITORY,
            "TOKEN": self.TOKEN,
            "SOURCE": str(root / "source"),
            "TARGET": "Formula",
            "VERSION": self.VERSION,
            "GITHUB_OUTPUT": str(root / "output.txt"),
            "TMPDIR": str(root / "scratch"),
        }
        variables.update(overrides)
        environment = self.git_environment({})
        for name, value in variables.items():
            if value is None:
                environment.pop(name, None)
            else:
                environment[name] = value
        result = subprocess.run(
            ["bash", str(self.SCRIPT)],
            cwd=root,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
            timeout=self.TIMEOUT_S,
        )
        printed = result.stdout + result.stderr
        header = base64.b64encode(f"x-access-token:{self.TOKEN}".encode()).decode()
        assert self.TOKEN not in printed
        assert header not in printed
        assert list((root / "scratch").iterdir()) == []
        return result

    def states(self, root: Path) -> List[str]:
        return (root / "output.txt").read_text(encoding="utf-8").splitlines()

    @pytest.fixture
    def bare(self, tmp_path: Path) -> Path:
        repository = tmp_path / "server" / "acme" / "tap.git"
        repository.mkdir(parents=True)
        self.git(repository, "init", "--quiet", "--bare", "--initial-branch=main")
        seed = tmp_path / "seed"
        seed.mkdir()
        self.git(seed, "init", "--quiet", "--initial-branch=main")
        (seed / "README.md").write_text("The tap.\n", encoding="utf-8")
        self.git(seed, "add", "--all")
        self.git(seed, "commit", "--quiet", "--message", "Initial commit")
        self.git(seed, "push", "--quiet", str(repository), "main")
        (tmp_path / "source").mkdir()
        (tmp_path / "source" / "hscaffold.rb").write_bytes(self.FORMULA)
        (tmp_path / "scratch").mkdir()
        return repository

    @pytest.mark.parametrize("name", ["REPOSITORY", "TOKEN"])
    def test_an_unconfigured_destination_publishes_nothing_and_says_so(
        self, tmp_path: Path, bare: Path, name: str
    ) -> None:
        result = self.push(tmp_path, **{name: ""})

        assert result.returncode == 0, result.stdout + result.stderr
        assert self.NOT_CONFIGURED in result.stdout
        assert self.states(tmp_path) == ["state=not-configured"]
        assert self.commits(bare) == 1

    def test_the_first_run_publishes_the_files_in_a_commit_naming_the_version(self, tmp_path: Path, bare: Path) -> None:
        result = self.push(tmp_path)

        assert result.returncode == 0, result.stdout + result.stderr
        assert f"Published version {self.VERSION} to {self.REPOSITORY}." in result.stdout
        assert self.states(tmp_path) == ["state=published"]
        clone = self.fresh_clone(bare, tmp_path / "check")
        assert (clone / "Formula" / "hscaffold.rb").read_bytes() == self.FORMULA
        assert self.commits(bare) == 2
        assert self.git(bare, "log", "-1", "--format=%s") == f"hscaffold {self.VERSION}"
        author = self.git(bare, "log", "-1", "--format=%an <%ae>")
        assert author == "github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>"

    def test_a_second_run_with_the_same_files_adds_no_commit(self, tmp_path: Path, bare: Path) -> None:
        first = self.push(tmp_path)

        second = self.push(tmp_path)

        assert first.returncode == 0, first.stdout + first.stderr
        assert second.returncode == 0, second.stdout + second.stderr
        assert f"Version {self.VERSION} is already published to {self.REPOSITORY}." in second.stdout
        assert self.states(tmp_path) == ["state=published", "state=already-published"]
        assert self.commits(bare) == 2

    def test_a_changed_source_file_publishes_a_new_commit(self, tmp_path: Path, bare: Path) -> None:
        first = self.push(tmp_path)
        changed = self.FORMULA + b"# changed\n"
        (tmp_path / "source" / "hscaffold.rb").write_bytes(changed)

        second = self.push(tmp_path)

        assert first.returncode == 0, first.stdout + first.stderr
        assert second.returncode == 0, second.stdout + second.stderr
        assert self.states(tmp_path) == ["state=published", "state=published"]
        assert self.commits(bare) == 3
        clone = self.fresh_clone(bare, tmp_path / "check")
        assert (clone / "Formula" / "hscaffold.rb").read_bytes() == changed

    def test_a_nested_target_is_created_with_every_file_of_the_source(self, tmp_path: Path, bare: Path) -> None:
        (tmp_path / "source" / "locale").mkdir()
        (tmp_path / "source" / "locale" / "en.yaml").write_bytes(b"PackageLocale: en-GB\n")
        target = "manifests/g/Gpbcom/HarnessScaffold/1.2.3"

        result = self.push(tmp_path, TARGET=target)

        assert result.returncode == 0, result.stdout + result.stderr
        clone = self.fresh_clone(bare, tmp_path / "check")
        assert (clone / target / "hscaffold.rb").read_bytes() == self.FORMULA
        assert (clone / target / "locale" / "en.yaml").read_bytes() == b"PackageLocale: en-GB\n"

    def test_a_run_without_an_output_file_still_publishes(self, tmp_path: Path, bare: Path) -> None:
        result = self.push(tmp_path, GITHUB_OUTPUT=None)

        assert result.returncode == 0, result.stdout + result.stderr
        assert not (tmp_path / "output.txt").exists()
        assert self.commits(bare) == 2

    def test_a_missing_source_folder_is_refused(self, tmp_path: Path, bare: Path) -> None:
        missing = tmp_path / "absent"

        result = self.push(tmp_path, SOURCE=str(missing))

        assert result.returncode == 2, result.stdout + result.stderr
        assert f"The folder {missing} does not exist." in result.stdout + result.stderr
        assert self.commits(bare) == 1

    def test_a_repository_that_does_not_exist_cannot_be_cloned(self, tmp_path: Path, bare: Path) -> None:
        result = self.push(tmp_path, REPOSITORY="acme/absent")

        assert result.returncode == 1, result.stdout + result.stderr
        assert "The repository acme/absent could not be cloned." in result.stdout + result.stderr
        assert self.commits(bare) == 1

    def test_a_refused_push_is_reported(self, tmp_path: Path, bare: Path) -> None:
        hook = bare / "hooks" / "pre-receive"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)

        result = self.push(tmp_path)

        assert result.returncode == 1, result.stdout + result.stderr
        assert f"The repository {self.REPOSITORY} could not be pushed." in result.stdout + result.stderr
        assert self.commits(bare) == 1
