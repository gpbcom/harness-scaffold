from __future__ import annotations

import asyncio
import logging
from pathlib import Path

import keyring
import keyring.backends.null
import keyring.core
import pytest

from hscaffold.extension.adapter.git.github.protection.protection import GitHubProtectionReader
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.pipeline.step.step import PipelineStep
from tests.module.adoption.pipeline.step.helpers import (
    BAD_WORKFLOW,
    PRE_COMMIT,
    WORKFLOW,
    a_linter_rule,
    a_scan,
    a_step,
    a_token,
    write,
    write_bad_workflow,
    write_code_owners,
    write_pre_commit,
    write_token_workflow,
    write_workflow,
)


class TestPipelineStep:
    def test_it_is_the_step_of_the_pipeline_stage(self) -> None:
        assert PipelineStep.STAGE == AdoptStage.PIPELINE

    def test_a_ci_job_and_a_code_owners_file_each_give_a_rule_with_its_file_and_line(self, tmp_path: Path) -> None:
        scan = a_scan(tmp_path, ci_files=[write_workflow(tmp_path)], code_owners=[write_code_owners(tmp_path)])
        step, state, _ = a_step(tmp_path, scan)
        asyncio.run(step.perform())
        by_origin = {rule.origin: rule for rule in state.rules}
        ci = by_origin[ExtractedRuleOrigin.CI].sources[0]
        owner = by_origin[ExtractedRuleOrigin.CODEOWNERS].sources[0]
        assert (ci.path, ci.tool) == (WORKFLOW, "ruff")
        assert ci.line_start is not None
        assert (owner.path, owner.line_start) == ("CODEOWNERS", 2)

    def test_plain_git_gives_no_protection_rule_and_a_gap_for_main_and_develop(self, tmp_path: Path) -> None:
        step, state, probe = a_step(tmp_path, a_scan(tmp_path, code_owners=[write_code_owners(tmp_path)]))
        asyncio.run(step.perform())
        assert all(rule.origin != ExtractedRuleOrigin.BRANCH_PROTECTION for rule in state.rules)
        gaps = [gap for gap in state.not_read if gap.part == ScanPart.GIT_HOST]
        assert [gap.subject.rsplit("/", 1)[-1] for gap in gaps] == ["main", "develop"]
        assert all(gap.kind == GapKind.NOT_READ and "token" in gap.reason for gap in gaps)
        assert "not read" in probe.output.getvalue()

    def test_a_linter_rule_and_a_ci_job_of_the_same_tool_end_as_one_rule(self, tmp_path: Path) -> None:
        scan = a_scan(tmp_path, ci_files=[write_workflow(tmp_path)])
        step, state, _ = a_step(tmp_path, scan, [a_linter_rule()])
        asyncio.run(step.perform())
        ruff = [rule for rule in state.rules if any(source.tool == "ruff" for source in rule.sources)]
        assert len(ruff) == 1
        assert ruff[0].id == "AR-01"
        assert {source.kind for source in ruff[0].sources} == {RuleSourceKind.LINTER_CONFIG, RuleSourceKind.CI}
        assert len(ruff[0].enforcers) == 2

    def test_a_pre_commit_configuration_with_three_hooks_gives_three_rules(self, tmp_path: Path) -> None:
        scan = a_scan(tmp_path, hooks=[write_pre_commit(tmp_path)])
        step, state, _ = a_step(tmp_path, scan)
        asyncio.run(step.perform())
        rules = [rule for rule in state.rules if rule.origin == ExtractedRuleOrigin.HOOK]
        assert [rule.sources[0].tool for rule in rules] == ["ruff", "mypy", "trailing-whitespace"]
        assert all(rule.sources[0].path == PRE_COMMIT and rule.enforcers for rule in rules)

    def test_a_literal_token_reaches_no_state_console_or_log(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        token = a_token()
        scan = a_scan(
            tmp_path, ci_files=[write_token_workflow(tmp_path, token)], code_owners=[write_code_owners(tmp_path)]
        )
        step, state, probe = a_step(tmp_path, scan)
        with caplog.at_level(logging.DEBUG):
            asyncio.run(step.perform())
        assert state.rules
        assert token not in state.model_dump_json()
        assert token not in probe.output.getvalue()
        assert token not in caplog.text
        assert all(token not in record.getMessage() for record in caplog.records)

    def test_an_unparsable_workflow_and_a_jenkinsfile_are_gaps_and_the_owners_rule_is_kept(
        self, tmp_path: Path
    ) -> None:
        write(tmp_path, "Jenkinsfile", "pipeline {}\n")
        scan = a_scan(tmp_path, ci_files=[write_bad_workflow(tmp_path)], code_owners=[write_code_owners(tmp_path)])
        step, state, probe = a_step(tmp_path, scan)
        asyncio.run(step.perform())
        ci_gaps = {gap.subject: gap for gap in state.not_read if gap.part == ScanPart.CI}
        assert set(ci_gaps) == {BAD_WORKFLOW, "Jenkinsfile"}
        assert all(gap.kind == GapKind.NOT_READ for gap in ci_gaps.values())
        assert [rule.origin for rule in state.rules if rule.origin == ExtractedRuleOrigin.CODEOWNERS]
        assert "Jenkinsfile" in probe.output.getvalue()
        assert PipelineStep.NO_CI not in probe.output.getvalue()

    def test_no_ci_is_shown(self, tmp_path: Path) -> None:
        step, _, probe = a_step(tmp_path, a_scan(tmp_path, code_owners=[write_code_owners(tmp_path)]))
        asyncio.run(step.perform())
        assert PipelineStep.NO_CI in probe.output.getvalue()

    def test_ids_continue_after_the_rules_already_in_the_state(self, tmp_path: Path) -> None:
        step, state, _ = a_step(
            tmp_path, a_scan(tmp_path, code_owners=[write_code_owners(tmp_path)]), [a_linter_rule("AR-07")]
        )
        asyncio.run(step.perform())
        assert [rule.id for rule in state.rules] == ["AR-07", "AR-08"]

    def test_a_state_with_no_scan_is_left_unchanged_and_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        step, state, probe = a_step(tmp_path, None, [a_linter_rule()])
        before = state.model_dump_json()
        with caplog.at_level(logging.WARNING):
            asyncio.run(step.perform())
        assert state.model_dump_json() == before
        assert probe.output.getvalue() == ""
        assert any(record.levelname == "WARNING" for record in caplog.records)

    def test_a_one_segment_address_is_a_gap_and_never_raises(self, tmp_path: Path) -> None:
        host = HostFinding(adapter_id="github", adapter_name="GitHub", remote="origin", address="github.com/foo")
        step, state, _ = a_step(tmp_path, a_scan(tmp_path, host=host))
        asyncio.run(step.perform())
        gaps = [gap for gap in state.not_read if gap.part == ScanPart.GIT_HOST]
        assert [gap.subject.rsplit("/", 1)[-1] for gap in gaps] == ["main", "develop"]
        assert all(rule.origin != ExtractedRuleOrigin.BRANCH_PROTECTION for rule in state.rules)

    def test_a_github_host_with_no_token_gives_a_gap_that_names_the_token(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("HSCAFFOLD_GITHUB_TOKEN", raising=False)
        monkeypatch.setattr(keyring.core, "_keyring_backend", keyring.backends.null.Keyring())
        host = HostFinding(adapter_id="github", adapter_name="GitHub", remote="origin", address="github.com/acme/app")
        step, state, _ = a_step(tmp_path, a_scan(tmp_path, host=host))
        asyncio.run(step.perform())
        gaps = [gap for gap in state.not_read if gap.part == ScanPart.GIT_HOST]
        assert [gap.subject.rsplit("/", 1)[-1] for gap in gaps] == ["main", "develop"]
        assert all(GitHubProtectionReader.TOKEN_HINT in gap.reason for gap in gaps)
        assert all(rule.origin != ExtractedRuleOrigin.BRANCH_PROTECTION for rule in state.rules)
