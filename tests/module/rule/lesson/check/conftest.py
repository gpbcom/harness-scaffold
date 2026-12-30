from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, Dict, List, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.lesson.lesson import Lesson
from hscaffold.module.rule.lesson.page.page import LessonPageFile


@pytest.fixture
def settings() -> RulesConfig:
    return RulesConfig()


@pytest.fixture
def project(tmp_path: Path) -> Path:
    harness = (
        "project:\n  name: demo\nlanguages: [python]\ngit:\n  host: github\n"
        "project-management:\n  tool: none\nai-tools:\n  - {id: claude-code, scope: project}\n"
        "modules:\n  rules: true\n"
    )
    registry = {"rules": {"RULE-1": [{"kind": "test", "path": "tests/test_a.py", "what": "Proves it."}]}}
    files: Dict[str, str] = {
        "harness.yaml": harness,
        ".harness/rules/index.md": (
            '# Rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** A statement.\n'
        ),
        ".harness/rules/pages/RULE-1.md": (
            '# <a id="rule-1"></a>RULE-1: Title\n\n## Rule\n\nA.\n\n## Why\n\nB.\n\n## Check\n\nC.\n'
        ),
        ".harness/rules/enforcement.json": json.dumps(registry),
        "tests/test_a.py": "x\n",
    }
    for name, content in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return tmp_path


@pytest.fixture
def a_lesson() -> Callable[..., Lesson]:
    def build(**changes: Union[int, str, List[str]]) -> Lesson:
        data: Dict[str, Union[int, str, List[str]]] = {
            "number": 1,
            "title": "A gap",
            "date": "2026-12-29",
            "seen": "It was seen.",
            "what": "It happened.",
            "cause": "A cause.",
        }
        data.update(changes)
        return Lesson.model_validate(data)

    return build


@pytest.fixture
def write_page(project: Path, settings: RulesConfig) -> Callable[[List[Lesson]], Path]:
    def write(lessons: List[Lesson]) -> Path:
        path = project / settings.lessons_file
        LessonPageFile().write(path, lessons)
        return path

    return write
