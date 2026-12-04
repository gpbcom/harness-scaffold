from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.managed.templates.template import Template


@pytest.fixture
def config_data() -> Dict[str, JsonValue]:
    return {
        "project": {"name": "acme-api", "description": "Billing API for Acme"},
        "languages": ["python", "typescript"],
        "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
        "project-management": {"tool": "jira", "site": "https://acme.atlassian.net", "project": "PRJ"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
        "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": False},
    }


@pytest.fixture
def config(config_data: Dict[str, JsonValue]) -> HarnessConfig:
    return HarnessConfigFile().validate(config_data)


@pytest.fixture
def a_template(tmp_path: Path) -> Callable[..., Template]:
    def build(content: bytes, template_id: str = "greeting", version: str = "1.0.0") -> Template:
        folder = tmp_path / "templates"
        folder.mkdir(exist_ok=True)
        path = folder / f"{template_id}.tpl"
        path.write_bytes(content)
        return Template(id=template_id, version=version, path=path)

    return build


@pytest.fixture
def no_templates() -> List[Template]:
    return []
