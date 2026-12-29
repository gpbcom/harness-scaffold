from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.qa.runner.commit.commit import CommitRun
from hscaffold.module.qa.runner.commit.factory.factory import CommitRunFactory
from tests.e2e.qa.runner.run.helpers import shipped_settings


class TestCommitRunFactory:
    def test_each_create_gives_a_new_run_carrying_the_arguments(self, tmp_path: Path) -> None:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        settings = shipped_settings()
        factory = CommitRunFactory(
            config,
            "0123456789abcdef0123456789abcdef01234567",
            tmp_path,
            tmp_path / "specs",
            tmp_path / "code",
            tmp_path / "runs",
            tmp_path / "scenarios",
            tmp_path / "ledger",
            tmp_path / "TICKET.md",
            ["1.3"],
            settings,
            "fleet-1",
            "seed-1",
            ["run-fleet"],
            "1.4",
            "baseline-run",
            ["docker"],
            tmp_path / "allowlist.txt",
            5.0,
        )

        first = factory.create()
        second = factory.create()

        assert isinstance(first, CommitRun)
        assert first is not second
        assert first.config is config
        assert first.commit == "0123456789abcdef0123456789abcdef01234567"
        assert (first.project, first.specs, first.code) == (tmp_path, tmp_path / "specs", tmp_path / "code")
        assert (first.runs, first.scenarios, first.ledger) == (
            tmp_path / "runs",
            tmp_path / "scenarios",
            tmp_path / "ledger",
        )
        assert first.ticket == tmp_path / "TICKET.md"
        assert list(first.delivered) == ["1.3"]
        assert first.settings is settings
        assert (first.fleet_version, first.seed, list(first.command)) == ("fleet-1", "seed-1", ["run-fleet"])
        assert (first.current, first.baseline_run) == ("1.4", "baseline-run")
        assert first.runtime is not None
        assert list(first.runtime) == ["docker"]
        assert (first.allowlist, first.start_timeout_s) == (tmp_path / "allowlist.txt", 5.0)
        assert first.verdict is None
