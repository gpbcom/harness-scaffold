from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.exception import SELifecycleDogfoodingOff
from tests.module.lifecycle.upgrade.upgrade.helpers import (
    CONFIG_TEXT,
    agent_spec,
    build_upgrade,
    instructions_spec,
    snapshot,
    write_templates,
)


def a_root(tmp_path: Path, name: str, with_config: bool = False) -> ScopeRoots:
    project = tmp_path / "project"
    home = tmp_path / "home"
    project.mkdir()
    home.mkdir()
    (project / "pyproject.toml").write_text(f'[project]\nname = "{name}"\nversion = "1.0.0"\n', encoding="utf-8")
    if with_config:
        (project / "harness.yaml").write_text(CONFIG_TEXT, encoding="utf-8")
    return ScopeRoots(project=project, home=home)


class TestUpgradeDogfooding:
    @pytest.mark.parametrize(
        ("assume_yes", "dry_run", "with_config"),
        [(False, False, False), (True, False, False), (False, True, False), (True, True, True)],
    )
    def test_the_engine_s_own_repository_is_refused_and_nothing_is_written(
        self, tmp_path: Path, assume_yes: bool, dry_run: bool, with_config: bool
    ) -> None:
        roots = a_root(tmp_path, "harness-scaffold", with_config)
        templates = tmp_path / "templates"
        write_templates(templates)
        before = snapshot(roots.project)
        upgrade, _ = build_upgrade(
            roots, templates, [instructions_spec(), agent_spec()], assume_yes=assume_yes, dry_run=dry_run
        )
        with pytest.raises(SELifecycleDogfoodingOff) as raised:
            asyncio.run(upgrade.upgrade())
        assert SELifecycleDogfoodingOff.EXIT_CODE == ExitCode.FAILURE
        assert str(roots.project) in raised.value.cause
        assert "harness-scaffold" in raised.value.cause
        assert "dogfooding" in raised.value.cause
        assert snapshot(roots.project) == before

    def test_the_global_scope_is_not_refused_for_that_reason(self, tmp_path: Path) -> None:
        roots = a_root(tmp_path, "harness-scaffold")
        templates = tmp_path / "templates"
        write_templates(templates)
        upgrade, _ = build_upgrade(
            roots, templates, [instructions_spec(), agent_spec()], scope=AiToolScope.GLOBAL, assume_yes=True
        )
        try:
            asyncio.run(upgrade.upgrade())
        except SELifecycleDogfoodingOff:
            pytest.fail("The global scope must not be refused as the engine's own repository.")
        except Exception:  # noqa: BLE001
            pass

    def test_another_project_upgrades_as_before(self, tmp_path: Path) -> None:
        roots = a_root(tmp_path, "acme-api", with_config=True)
        templates = tmp_path / "templates"
        write_templates(templates)
        upgrade, _ = build_upgrade(roots, templates, [instructions_spec(), agent_spec()], assume_yes=True)
        assert asyncio.run(upgrade.upgrade()) == ExitCode.SUCCESS
        assert (roots.project / "CLAUDE.md").is_file()
