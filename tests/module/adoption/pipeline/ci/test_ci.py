from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.git.exception import SEPipelineReadUnparsableError
from hscaffold.model.extension.adapter.git.pipeline.job.job import PipelineJob
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.module.adoption.pipeline.ci.ci import CiRuleReader
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering
from tests.module.adoption.pipeline.ci.stand_in_reader import StandInReader

LINT = ".github/workflows/lint.yml"
BAD = ".github/workflows/bad.yml"


def a_job(
    job: str = "lint",
    command: str = "ruff check .",
    path: str = LINT,
    calls: Optional[str] = None,
) -> PipelineJob:
    return PipelineJob(path=path, job=job, command=command, line_start=7, line_end=8, calls=calls)


def reader_for(root: Path, standin: StandInReader) -> CiRuleReader:
    return CiRuleReader(root, [standin], RuleNumbering([]))


def found(*paths: str) -> List[FileFinding]:
    return [FileFinding(path=path) for path in paths]


class TestCiRuleReader:
    def test_a_lint_job_gives_one_enforced_rule_with_its_file_and_line(self, tmp_path: Path) -> None:
        standin = StandInReader(jobs={LINT: [a_job()]})
        rules, gaps = reader_for(tmp_path, standin).read(found(LINT))
        assert gaps == []
        assert len(rules) == 1
        rule = rules[0]
        assert rule.id == "AR-01"
        assert rule.statement == "The `lint` job runs `ruff` and passes before a merge."
        assert rule.origin == ExtractedRuleOrigin.CI
        assert rule.status == ExtractedRuleStatus.EXTRACTED
        assert rule.enforced is True
        assert rule.enforcers == ["CI job lint: ruff check ."]
        source = rule.sources[0]
        assert source.kind == RuleSourceKind.CI
        assert (source.path, source.line_start, source.line_end) == (LINT, 7, 8)
        assert source.read_by == "stand-in"
        assert source.tool == "ruff"
        assert source.excerpt == "ruff check ."

    def test_an_echo_job_gives_no_rule(self, tmp_path: Path) -> None:
        standin = StandInReader(jobs={LINT: [a_job(job="hello", command="echo hello")]})
        rules, gaps = reader_for(tmp_path, standin).read(found(LINT))
        assert (rules, gaps) == ([], [])

    def test_a_calls_job_naming_no_tool_gives_the_opaque_rule(self, tmp_path: Path) -> None:
        call = a_job(job="verify", command="uses reusable", calls=".github/workflows/checks.yml")
        standin = StandInReader(jobs={LINT: [call]})
        rules, _ = reader_for(tmp_path, standin).read(found(LINT))
        assert len(rules) == 1
        rule = rules[0]
        assert rule.statement == "The `verify` job runs `.github/workflows/checks.yml` and passes before a merge."
        assert rule.enforcers == ["CI job verify: .github/workflows/checks.yml"]
        assert rule.sources[0].tool is None
        assert rule.enforced is True

    def test_an_unparsable_file_gives_a_gap_and_the_others_are_still_read(self, tmp_path: Path) -> None:
        error = SEPipelineReadUnparsableError(f"Cannot parse {BAD} at line 3.", "Fix the file.")
        standin = StandInReader(jobs={LINT: [a_job()]}, errors={BAD: error})
        rules, gaps = reader_for(tmp_path, standin).read(found(BAD, LINT))
        assert [rule.id for rule in rules] == ["AR-01"]
        assert len(gaps) == 1
        gap = gaps[0]
        assert (gap.kind, gap.part, gap.subject) == (GapKind.NOT_READ, ScanPart.CI, BAD)
        assert gap.reason == error.cause
        assert "line 3" in gap.reason

    def test_an_unparsable_file_is_logged_as_a_warning(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        error = SEPipelineReadUnparsableError(f"Cannot parse {BAD} at line 3.", "Fix the file.")
        standin = StandInReader(errors={BAD: error})
        with caplog.at_level(logging.DEBUG):
            reader_for(tmp_path, standin).read(found(BAD))
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_file_no_reader_claims_gives_a_gap(self, tmp_path: Path) -> None:
        standin = StandInReader()
        rules, gaps = reader_for(tmp_path, standin).read(found("ci/other.yml"))
        assert rules == []
        assert [(gap.kind, gap.part, gap.subject) for gap in gaps] == [(GapKind.NOT_READ, ScanPart.CI, "ci/other.yml")]
        assert gaps[0].reason == CiRuleReader.UNCLAIMED_REASON
        assert standin.read_paths == []

    def test_a_jenkinsfile_at_the_root_gives_a_found_and_not_read_gap(self, tmp_path: Path) -> None:
        (tmp_path / "Jenkinsfile").write_text("pipeline {}\n", encoding="utf-8")
        reader = reader_for(tmp_path, StandInReader())
        rules, gaps = reader.read([])
        assert rules == []
        assert [(gap.kind, gap.part, gap.subject, gap.reason) for gap in gaps] == [
            (
                GapKind.NOT_READ,
                ScanPart.CI,
                "Jenkinsfile",
                "Found, and not read: no Git host adapter reads this CI system.",
            )
        ]

    def test_ci_is_found_from_a_file_or_from_an_unclaimed_file(self, tmp_path: Path) -> None:
        reader = reader_for(tmp_path, StandInReader())
        assert reader.found_ci([]) is False
        assert reader.found_ci(found(LINT)) is True
        (tmp_path / ".travis.yml").write_text("language: python\n", encoding="utf-8")
        assert reader.found_ci([]) is True

    def test_a_masked_token_never_reaches_a_rule(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        token = "ghp_" + "a1B2c3D4e5" * 3 + "a1B2c3"
        job = a_job(command="ruff check . --token ${GH_TOKEN}")
        standin = StandInReader(jobs={LINT: [job]})
        with caplog.at_level(logging.DEBUG):
            rules, gaps = reader_for(tmp_path, standin).read(found(LINT))
        dumped = " ".join(rule.model_dump_json() for rule in rules) + " ".join(gap.model_dump_json() for gap in gaps)
        assert token not in dumped
        assert token not in caplog.text
        assert "${GH_TOKEN}" in dumped

    def test_the_rules_are_numbered_in_turn(self, tmp_path: Path) -> None:
        jobs = [a_job(), a_job(job="types", command="mypy src")]
        rules, _ = reader_for(tmp_path, StandInReader(jobs={LINT: jobs})).read(found(LINT))
        assert [rule.id for rule in rules] == ["AR-01", "AR-02"]
