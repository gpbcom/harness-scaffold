from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.skill.check import CommandSkillCheck
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig


class TestSkillParity:
    def _install(self, config: HarnessConfig, project: Path) -> None:
        adapter = ClaudeCodeAdapter()
        renderer = TemplateRenderer(adapter.templates())
        for spec in adapter.command_files(AiToolScope.PROJECT):
            target = project / spec.path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(renderer.render(spec.template, config).text, encoding="utf-8")

    def test_every_command_the_person_runs_is_a_skill_that_runs_it(self, project: Path) -> None:
        """Proves the parity row of ``TKT-34``."""
        config = HarnessConfigFile().load(project / "harness.yaml")
        adapter = ClaudeCodeAdapter()

        self._install(config, project)

        commands = adapter.commands().person_commands()
        assert commands
        for command in commands:
            for path in adapter.command_paths(command, AiToolScope.PROJECT):
                assert command.line() in (project / path).read_text(encoding="utf-8")
        assert CommandSkillCheck().problems(config, project, project.parent / "home") == []

    def test_a_command_whose_skill_is_missing_or_runs_something_else_is_named(self, project: Path) -> None:
        """Proves the parity row of ``TKT-34``."""
        config = HarnessConfigFile().load(project / "harness.yaml")
        adapter = ClaudeCodeAdapter()
        self._install(config, project)
        first, second = adapter.commands().person_commands()[:2]
        (project / adapter.command_paths(first, AiToolScope.PROJECT)[0]).unlink()
        (project / adapter.command_paths(second, AiToolScope.PROJECT)[0]).write_text("nothing\n", encoding="utf-8")

        problems = CommandSkillCheck().problems(config, project, project.parent / "home")

        assert len(problems) == 2
        assert any(f"has no skill {first.name}" in problem for problem in problems)
        assert any(f"skill {second.name} at" in problem for problem in problems)
