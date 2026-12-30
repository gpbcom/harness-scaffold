from __future__ import annotations

# Standard library imports
import os
import re
import shlex
import subprocess
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pipeline.release.release import ReleaseJobRender
from hscaffold.module.setup.generation.pipeline.render import PipelineRender
from tests.extension.adapter.git.pipeline.host_schema import HostSchema


class TestArtefact:
    LOCAL = 'hscaffold release "$VERSION" --local'
    TAGS = {
        "github": 'git tag "v$VERSION"',
        "gitlab": '"ref=main"',
        "bitbucket": '\\"target\\": {\\"hash\\":',
    }
    STUB = '#!/bin/sh\necho "$(basename "$0") $*" >> "$CALLS"\n'
    SECRETS = {"github": "${{ secrets.PYPI_TOKEN }}", "gitlab": "$PYPI_TOKEN", "bitbucket": "$PYPI_TOKEN"}

    def _config(self, host: str) -> HarnessConfig:
        artefacts: List[JsonValue] = [
            {
                "name": "library",
                "kind": "package",
                "pack": "python",
                "publish-to": "https://upload.pypi.org/legacy/",
                "credential-key": "pypi-token",
            },
            {"name": "bundle", "kind": "archive", "paths": ["README.md"]},
        ]
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": host},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "release": {"artefacts": artefacts},
        }
        return HarnessConfig.model_validate(data)

    def _text(self, host: str) -> str:
        (file,) = PipelineRender().render(self._config(host))
        return file.text

    def _commands(self, host: str) -> List[str]:
        """The shell commands of the release job that run when the tag exists, in order."""
        document = yaml.safe_load(self._text(host))
        match host:
            case "github":
                steps = document["jobs"]["release"]["steps"]
                return [step["run"] for step in steps if "run" in step and "!= 'true'" not in step.get("if", "")]
            case "gitlab":
                return document["release"]["script"]
            case _:
                items = document["pipelines"]["custom"]["release"]
                (release,) = [item["step"] for item in items if item.get("step", {}).get("name") == "Release"]
                return release["script"]

    def _calls(self, host: str, folder: Path) -> List[str]:
        """Run the release job on a tagged version with stand-in programs, and give what they were asked."""
        stubs = folder / "bin"
        stubs.mkdir()
        for name in ("git", "pip", "uv", "hscaffold", "curl", "gh"):
            program = stubs / name
            answer = 'case "$1" in ls-remote) echo found ;; esac\n' if name == "git" else ""
            program.write_text(self.STUB + answer, encoding="utf-8")
            program.chmod(0o755)
        calls = folder / "calls.log"
        environment = {
            **os.environ,
            "PATH": f"{stubs}{os.pathsep}{os.environ['PATH']}",
            "CALLS": str(calls),
            "VERSION": "1.0.0",
            "version": "1.0.0",
            "GITHUB_OUTPUT": str(folder / "output"),
        }
        script = "set -e\n" + "\n".join(self._commands(host))
        subprocess.run(["bash", "-c", script], cwd=folder, env=environment, check=True)
        return calls.read_text(encoding="utf-8").splitlines()

    def test_a_release_with_artefacts_has_artefacts(self) -> None:
        assert ReleaseJobRender().has_artefacts(self._config("github")) is True

    @pytest.mark.parametrize("release", [None, {}, {"artefacts": []}], ids=["no-section", "empty", "no-artefact"])
    def test_a_release_without_an_artefact_has_none(self, release: JsonValue) -> None:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if release is not None:
            data["release"] = release
        assert ReleaseJobRender().has_artefacts(HarnessConfig.model_validate(data)) is False

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_release_job_builds_checks_tags_releases_publishes_and_comes_back_in_order(self, host: str) -> None:
        text = self._text(host)
        position = 0
        for step in [
            "uv version ${VERSION}",
            "uv build --out-dir dist",
            self.LOCAL,
            self.TAGS[host],
            self.LOCAL,
            "HSCAFFOLD_RELEASE_ARTEFACT",
            "Release $VERSION back",
        ]:
            found = text.find(step, position)
            assert found >= 0, f"{step!r} is missing or out of order"
            position = found + len(step)
        assert text.count(self.LOCAL) == 3
        assert "9999.9999.9999" not in text

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_only_the_published_artefact_has_a_publish_step_with_its_secret(self, host: str) -> None:
        text = self._text(host)
        published = re.findall(r"HSCAFFOLD_RELEASE_ARTEFACT(?:=|: )[\\\"']*([A-Za-z0-9._-]+)", text)
        assert published == ["library"]
        host_release = text.find(self.LOCAL, text.find(self.TAGS[host]))
        way_back = text.find("Release $VERSION back")
        assert 0 <= host_release < text.find(self.SECRETS[host], host_release) < way_back

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_release_commit_never_adds_the_artefacts_folder(self, host: str) -> None:
        allowed = {"-u", "--update", "--", "CHANGELOG.md", "docs/releases/v$VERSION"}
        added = {
            argument.rstrip("/")
            for arguments in re.findall(r"git add ([^\n;&|]*)", self._text(host))
            for argument in shlex.split(arguments)
        }
        assert added <= allowed
        assert {"CHANGELOG.md", "docs/releases/v$VERSION"} <= added

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_the_rendered_pipeline_with_artefacts_has_no_schema_problem(self, host: str) -> None:
        assert HostSchema(host).problems(self._text(host)) == []

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket"])
    def test_a_run_again_after_the_tag_builds_the_files_of_the_tag_before_it_uses_them(
        self, host: str, tmp_path: Path
    ) -> None:
        calls = self._calls(host, tmp_path)
        expected = [
            "git checkout --detach v1.0.0",
            "uv version 1.0.0",
            "uv build --out-dir dist",
            "hscaffold release 1.0.0 --local",
        ]
        positions = [next(index for index, call in enumerate(calls) if call.startswith(step)) for step in expected]
        assert positions == sorted(positions)
        assert not any(call.startswith(("git commit", "git tag")) for call in calls)
