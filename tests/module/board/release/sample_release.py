from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path


class SampleRelease:
    """A Git repository with a release tag and three merge commits on ``develop`` after it."""

    def _git(self, repository: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=repository, check=True, capture_output=True)

    def _merge(self, repository: Path, topic: str, subject: str, body: str = "") -> None:
        self._git(repository, "checkout", "-q", "-b", topic, "develop")
        name = topic.replace("/", "-") + ".txt"
        (repository / name).write_text(topic + "\n", encoding="utf-8")
        self._git(repository, "add", "-A")
        self._git(repository, "commit", "-q", "-m", "Work on " + topic)
        self._git(repository, "checkout", "-q", "develop")
        message = ["-m", subject, "-m", body] if body else ["-m", subject]
        self._git(repository, "merge", "-q", "--no-ff", *message, topic)

    def create(self, root: Path) -> Path:
        repository = root / "release-repository"
        repository.mkdir(parents=True)
        self._git(repository, "init", "-q", "-b", "main")
        self._git(repository, "config", "user.name", "Sample Author")
        self._git(repository, "config", "user.email", "sample@example.com")
        self._git(repository, "config", "commit.gpgsign", "false")
        (repository / "README.md").write_text("# Sample\n", encoding="utf-8")
        (repository / "harness.yaml").write_text(
            "project:\n  name: demo\n"
            "languages: [python]\n"
            "git:\n  host: plain\n  main-branch: main\n  development-branch: develop\n"
            "project-management:\n  tool: none\n"
            "ai-tools:\n  - {id: claude-code, scope: project}\n",
            encoding="utf-8",
        )
        self._git(repository, "add", "-A")
        self._git(repository, "commit", "-q", "-m", "Initial commit")
        self._git(repository, "tag", "v1.1.0")
        self._git(repository, "tag", "not-a-version")
        self._git(repository, "branch", "develop")
        self._git(repository, "checkout", "-q", "develop")
        self._merge(repository, "feature/T1.01", "T1.01: merge feature/T1.01 into develop (#11)")
        self._merge(
            repository, "bugfix/fix-login", "Merge pull request #12 from owner/bugfix/fix-login", "Fix the login"
        )
        self._merge(repository, "other-work", "Merge branch other-work (#13)")
        return repository.resolve()
