from __future__ import annotations

import asyncio
from typing import Dict, List, Tuple

import pytest

from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class TestInterviewSkill:
    VERSION = "0.1.0"
    TEXTS = (
        "docs/INTERVIEW.md",
        "one question at a time",
        "(Recommended)",
        "(Proposed)",
        "not applicable",
        "Only the person answers",
    )

    def _interview_files(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig
    ) -> List[Tuple[ManagedFile, bytes]]:
        files, _ = ScopeRender(roots.of(scope), scope).render(config)
        return [(managed, data) for managed, data in files if managed.path.endswith("interview/SKILL.md")]

    def test_the_rendered_files_hold_the_skill_at_its_paths(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig, expected_paths: List[str]
    ) -> None:
        found = self._interview_files(roots, scope, config)
        assert [managed.path for managed, _ in found] == sorted(expected_paths)
        for managed, _ in found:
            assert managed.kind == ManagedFileKind.SKILL
            assert managed.template.endswith("interview")

    def test_the_manifest_lists_the_skill(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig, expected_paths: List[str]
    ) -> None:
        files, _ = ScopeRender(roots.of(scope), scope).render(config)
        manifest = Generation(roots.of(scope), scope, self.VERSION).generate(files)
        listed = {entry.path for entry in manifest.files}
        assert set(expected_paths) <= listed
        for path in expected_paths:
            assert (roots.of(scope) / path).is_file()

    def test_the_doctor_finds_no_fault_with_the_skill(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig, expected_paths: List[str]
    ) -> None:
        files, _ = ScopeRender(roots.of(scope), scope).render(config)
        Generation(roots.of(scope), scope, self.VERSION).generate(files)
        diagnostic = asyncio.run(Doctor(roots, self.VERSION, scope).diagnose())
        by_subject: Dict[str, List[CheckStatus]] = {}
        for check in diagnostic.checks:
            by_subject.setdefault(check.subject, []).append(check.status)
        for path in expected_paths:
            assert (roots.of(scope) / path).is_file()
            assert set(by_subject.get(path, [CheckStatus.OK])) == {CheckStatus.OK}
        assert CheckStatus.FAIL not in {check.status for check in diagnostic.checks}

    def test_the_text_opens_with_its_front_matter(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig
    ) -> None:
        found = self._interview_files(roots, scope, config)
        assert found
        for _, data in found:
            text = data.decode("utf-8")
            assert text.startswith("---\n")
            front = text.split("---\n", 2)[1].splitlines()
            assert "name: interview" in front
            assert any(line.startswith("description:") for line in front)

    @pytest.mark.parametrize("expected", TEXTS)
    def test_the_text_holds_each_rule_of_the_interview(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig, expected: str
    ) -> None:
        found = self._interview_files(roots, scope, config)
        assert found
        for _, data in found:
            assert expected in data.decode("utf-8")

    def test_the_claude_code_skill_names_the_question_tool(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig, tool_id: str
    ) -> None:
        found = self._interview_files(roots, scope, config)
        assert found
        for _, data in found:
            assert tool_id != "claude-code" or "AskUserQuestion" in data.decode("utf-8")
