from __future__ import annotations

from typing import List, Tuple

import pytest

from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class TestRuleAddSkill:
    VERSION = "0.1.0"
    COMMAND = "hscaffold rule add <draft>"
    TEXTS = (
        "hscaffold rule add",
        "temporary folder",
        "broken",
        "clean",
        "up to three times",
        "Only the person approves",
        "never pass --yes",
    )

    def _rule_add_files(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig
    ) -> List[Tuple[ManagedFile, bytes]]:
        files, _ = ScopeRender(roots.of(scope), scope).render(config)
        return [(managed, data) for managed, data in files if managed.path.endswith("rule-add/SKILL.md")]

    def test_the_rendered_files_hold_the_skill_at_its_paths(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig, expected_paths: List[str]
    ) -> None:
        found = self._rule_add_files(roots, scope, config)
        assert [managed.path for managed, _ in found] == sorted(expected_paths)
        for managed, _ in found:
            assert managed.kind == ManagedFileKind.SKILL
            assert managed.template.endswith("rule-add")

    def test_the_manifest_lists_the_skill(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig, expected_paths: List[str]
    ) -> None:
        files, _ = ScopeRender(roots.of(scope), scope).render(config)
        manifest = Generation(roots.of(scope), scope, self.VERSION).generate(files)
        listed = {entry.path for entry in manifest.files}
        assert set(expected_paths) <= listed
        for path in expected_paths:
            assert (roots.of(scope) / path).is_file()

    def test_the_text_opens_with_its_front_matter(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig
    ) -> None:
        found = self._rule_add_files(roots, scope, config)
        assert found
        for _, data in found:
            text = data.decode("utf-8")
            assert text.startswith("---\n")
            front = text.split("---\n", 2)[1].splitlines()
            assert "name: rule-add" in front
            assert any(line.startswith("description:") for line in front)

    def test_the_text_holds_no_template_markup(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig
    ) -> None:
        found = self._rule_add_files(roots, scope, config)
        assert found
        for _, data in found:
            text = data.decode("utf-8")
            assert "{{" not in text
            assert "{%" not in text

    @pytest.mark.parametrize("expected", TEXTS)
    def test_the_text_holds_each_rule_of_the_skill(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig, expected: str
    ) -> None:
        found = self._rule_add_files(roots, scope, config)
        assert found
        for _, data in found:
            assert expected in data.decode("utf-8")

    def test_the_only_command_line_never_passes_yes(
        self, roots: ScopeRoots, scope: AiToolScope, config: HarnessConfig
    ) -> None:
        found = self._rule_add_files(roots, scope, config)
        assert found
        for _, data in found:
            lines = [line.strip() for line in data.decode("utf-8").splitlines()]
            commands = [line for line in lines if line.startswith("hscaffold rule add")]
            assert commands == [self.COMMAND]
            assert not [line for line in lines if "hscaffold" in line and "--yes" in line]
