from __future__ import annotations

# Standard library imports
import os
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.ci.workflows.helpers import jobs, steps


class TestReleaseVideo:
    WORKFLOW: ClassVar[str] = "release.yml"
    DOWNLOAD: ClassVar[Dict[str, JsonValue]] = {
        "name": "Screencast",
        "uses": "actions/download-artifact@v4",
        "with": {"name": "screencast", "path": "build/demo"},
    }
    FAKE_GH: ClassVar[str] = """#!/bin/sh
case "$1 $2" in
  "release view") case "$*" in *--json*) cat "$STAND_IN_ASSETS" ;; esac ;;
  "release upload") echo "$3 $4" >> "$STAND_IN_UPLOADS" ;;
  *) echo "Unexpected gh $*" >&2; exit 1 ;;
esac
"""
    FAKE_UV: ClassVar[str] = '#!/bin/sh\ncat "$STAND_IN_MISSING"\n'

    def release_step(self) -> Dict[str, JsonValue]:
        found = [step for step in steps(self.WORKFLOW, "publish-release") if step.get("name") == "Release"]
        assert len(found) == 1
        return found[0]

    def release(self, tmp_path: Path, attached: List[str], missing: List[str]) -> Dict[str, List[str]]:
        """Run the Release step's script on a release that exists, with stand-ins for gh and uv."""
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        for name, text in (("gh", self.FAKE_GH), ("uv", self.FAKE_UV)):
            (bin_dir / name).write_text(text, encoding="utf-8")
            (bin_dir / name).chmod(0o755)
        (tmp_path / "assets").write_text("".join(f"{name}\n" for name in attached), encoding="utf-8")
        (tmp_path / "missing").write_text("".join(f"{name}\n" for name in missing), encoding="utf-8")
        env = {
            **os.environ,
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "TAG": "v1.0.0",
            "GITHUB_OUTPUT": str(tmp_path / "output"),
            "STAND_IN_ASSETS": str(tmp_path / "assets"),
            "STAND_IN_MISSING": str(tmp_path / "missing"),
            "STAND_IN_UPLOADS": str(tmp_path / "uploads"),
        }
        result = subprocess.run(
            ["bash", "-e", "-c", str(self.release_step()["run"])],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        uploads = tmp_path / "uploads"
        return {
            "uploads": uploads.read_text(encoding="utf-8").splitlines() if uploads.is_file() else [],
            "output": (tmp_path / "output").read_text(encoding="utf-8").splitlines(),
        }

    def test_the_demo_job_calls_the_screencast_workflow(self) -> None:
        assert jobs(self.WORKFLOW).get("demo") == {
            "needs": "plan",
            "uses": "./.github/workflows/demo.yml",
            "permissions": {"contents": "read"},
        }

    def test_a_dry_run_renders_the_screencast_too(self) -> None:
        every = jobs(self.WORKFLOW)
        assert "demo" in every
        assert "if" not in every["demo"]

    def test_the_site_is_built_with_the_rendered_screencast(self) -> None:
        site = jobs(self.WORKFLOW)["site"]
        assert site["needs"] == ["plan", "demo"]
        assert site["with"] == {
            "version": "${{ needs.plan.outputs.version }}",
            "pages": "${{ needs.plan.outputs.publish == 'true' }}",
            "video": True,
        }

    def test_the_github_release_downloads_the_screencast_before_its_release_step(self) -> None:
        found = steps(self.WORKFLOW, "publish-release")
        assert self.DOWNLOAD in found
        assert found.index(self.DOWNLOAD) < found.index(self.release_step())

    def test_the_github_release_has_its_five_steps_in_order(self) -> None:
        names = [step.get("name") for step in steps(self.WORKFLOW, "publish-release")]
        assert names == [None, None, None, "Screencast", "Release"]

    @pytest.mark.parametrize(
        ("attached", "uploaded", "state"),
        [
            ([], ["hscaffold-demo.mp4", "hscaffold-demo.gif"], "published"),
            (["hscaffold-demo.gif"], ["hscaffold-demo.mp4"], "published"),
            (["hscaffold-demo.mp4"], ["hscaffold-demo.gif"], "published"),
            (["hscaffold-demo.mp4", "hscaffold-demo.gif"], [], "already-published"),
        ],
        ids=["neither-attached", "gif-attached", "mp4-attached", "both-attached"],
    )
    def test_the_release_step_uploads_only_the_cuts_the_release_lacks(
        self, tmp_path: Path, attached: List[str], uploaded: List[str], state: str
    ) -> None:
        result = self.release(tmp_path, attached, [])

        assert result["uploads"] == [f"v1.0.0 build/demo/{name}" for name in uploaded]
        assert result["output"] == [f"state={state}"]

    def test_the_cuts_are_uploaded_after_the_missing_archives(self, tmp_path: Path) -> None:
        result = self.release(tmp_path, [], ["hscaffold.tar.gz"])

        assert result["uploads"] == [
            "v1.0.0 release/hscaffold.tar.gz",
            "v1.0.0 build/demo/hscaffold-demo.mp4",
            "v1.0.0 build/demo/hscaffold-demo.gif",
        ]
