from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template


@pytest.fixture(scope="class")
def generated_project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    config = HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
    )
    pack = PythonPack()
    root = tmp_path_factory.mktemp("generated") / "project"
    for file in pack.toolchain_skeleton(config, ["."], "default"):
        renderer = TemplateRenderer([Template(id=file.template, version="1", path=pack.template_path(file.template))])
        text = renderer.render(file.template, config).text
        target = root / file.target_path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    return root
