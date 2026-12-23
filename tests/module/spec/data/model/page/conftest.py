from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    """A project with a specifications folder made by the spec init: F11's data folder with an empty Contents."""
    project = tmp_path / "project"
    home = tmp_path / "home"
    project.mkdir()
    home.mkdir()
    config = (
        "project:\n  name: demo\nlanguages:\n- python\ngit:\n  host: github\nproject-management:\n  tool: none\n"
        "ai-tools:\n- id: claude-code\n  scope: project\nmodules:\n  specs: true\n"
    )
    (project / "harness.yaml").write_text(config, encoding="utf-8")
    pages = {
        "docs/specs/README.md": "# 🏠 Demo specifications\n",
        "docs/specs/02-functional/README.md": "# 🧩 Functional capabilities\n",
        "docs/specs/02-functional/f11-requirements-interview/README.md": "# 📚 F11 Requirements interview\n",
        "docs/specs/02-functional/f11-requirements-interview/data/README.md": (
            "# 🗃️ Data\n\n## Contents\n\n_None yet._\n"
        ),
        "docs/specs/06-decisions/README.md": "# 📜 Decisions\n\n## Contents\n\n_None yet._\n",
    }
    for relative, text in pages.items():
        path = project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return ScopeRoots(project=project, home=home)
