from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable, Dict, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.company.pin.pin import CompanyPins
from tests.extension.registry.source.conftest import local_source
from tests.extension.registry.source.local_source import LocalSource

__all__ = ["company_source", "extending_project", "local_source"]


@pytest.fixture
def company_source(local_source: Callable[[str], LocalSource], tmp_path: Path) -> LocalSource:
    """A signed company configuration at 1.0.0, which pins a rule pack and overrides CLAUDE.md."""
    rules = local_source("rules").with_manifest("rule", "acme-rules", ">=0").with_file("rules/one.md", "one\n")
    rules.tag("1.0.0")
    scratch = tmp_path / "company-scratch"
    scratch.mkdir()
    packs = PackSource(scratch)
    packs.install(run(packs.preview(PackKind.RULE, rules.url, "1.0.0")))
    company = (
        local_source("company")
        .with_manifest("company", "acme", ">=0")
        .with_file(
            "harness.yaml", "orchestrator:\n  max-agents: 6\n  report-interval-s: 90\nlocked:\n  - rules.packs\n"
        )
        .with_file("overrides/CLAUDE.md", "# Acme 1.0.0\n")
        .with_file("hscaffold.lock", (scratch / "hscaffold.lock").read_text(encoding="utf-8"))
    )
    return company.tag("1.0.0")


@pytest.fixture
def extending_project(tmp_path: Path) -> Callable[..., Path]:
    """Build a sample project; with a company source it extends that source at 1.0.0 and has its pins installed."""

    def build(name: str, company: Optional[LocalSource] = None, keys: Optional[Dict[str, JsonValue]] = None) -> Path:
        root = tmp_path / name
        root.mkdir()
        data: Dict[str, JsonValue] = {
            "project": {"name": name},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            **(keys or {}),
        }
        if company:
            data["extends"] = f"{company.url}@1.0.0"
            packs = PackSource(root)
            pin = packs.install(run(packs.preview(PackKind.COMPANY, company.url, "1.0.0")))
            run(CompanyPins(root).install(PackStore(root).folder(PackKind.COMPANY, pin.name)))
        (root / "harness.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return root

    return build
