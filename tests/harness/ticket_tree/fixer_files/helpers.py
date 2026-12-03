from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from bootstrap_harness.plans.rendering.plan_page import PlanPage
from bootstrap_harness.plans.rendering.plan_reader import PlanReader
from tests.harness.ticket_tree.helpers import OTHER, TICKET, TICKET_FOLDER, add_ticket, git, make_repo, run

ENTITIES = "backend/svc/src/erp_svc/entities"
BASE_SERVICE = f"{ENTITIES}/base_service.py"
BASE_REPOSITORY = f"{ENTITIES}/base_repository.py"
NEW_MODULE = f"{ENTITIES}/entity_operations.py"
REGISTRY = f"{ENTITIES}/registry.py"
OLD_SUB_FOLDER_FILE = f"{ENTITIES}/legacy/old.py"
THING = "backend/svc/src/erp_svc/other/thing.py"
MOVES = "tests/harness/layout/moves"
MOVED = ["test_one.py", "test_two.py"]
HELD_BY_OTHER = f"{ENTITIES}/shared_rules.py"
APPROVED = "**Plan:** 🟢 Approved"
TASKS: List[Dict[str, JsonValue]] = [
    {
        "id": "K01",
        "title": "The base classes",
        "agent": "implementer",
        "depends_on": ["K03"],
        "files": [BASE_SERVICE, BASE_REPOSITORY],
        "brief": "Write the base classes.",
        "done_when": "Their tests pass.",
        "wave": 2,
    },
    {
        "id": "K02",
        "title": "The other thing",
        "agent": "implementer",
        "depends_on": ["K03"],
        "files": [THING, REGISTRY],
        "brief": "Write the other thing and the registry.",
        "done_when": "Its tests pass.",
        "wave": 2,
    },
    {
        "id": "K03",
        "title": "The tests of the moves",
        "agent": "test-writer",
        "depends_on": [],
        "files": [f"{MOVES}/{name}" for name in MOVED],
        "brief": "Write the tests of the moves.",
        "done_when": "They load.",
        "wave": 1,
    },
]


def write(root: Path, files: Dict[str, str]) -> None:
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def plan_text(ticket: str, tasks: List[Dict[str, JsonValue]]) -> str:
    """Return an approved ``PLAN.md`` holding ``tasks``, rendered as ``plan.py render`` writes it."""
    page = f"# {ticket}: Plan\n\n{APPROVED}\n\n## Task graph\n\n```json\n{json.dumps(tasks)}\n```\n"
    return PlanPage().render(page)


def plan_files(main: Path, task: str) -> List[str]:
    """Return the files the json block of the ticket's ``PLAN.md`` lists for ``task``."""
    text = (main / TICKET_FOLDER / "PLAN.md").read_text(encoding="utf-8")
    for item in PlanReader().read_graph(text)[1]:
        if item.get("id") == task:
            files = item.get("files")
            assert isinstance(files, list)
            return [str(name) for name in files]
    raise AssertionError(task)


def own_paths(main: Path) -> List[str]:
    """Return the ticket's own files, from its state."""
    state = json.loads((main / ".git" / "erp" / TICKET / "state.json").read_text(encoding="utf-8"))
    return [str(path) for path in state["paths"]]


def planned_repo(base: Path) -> Path:
    """Return a checkout whose ticket is prepared with an approved plan of three tasks over committed files."""
    main = make_repo(base)
    write(
        main,
        {
            BASE_SERVICE: "class BaseService:\n    pass\n",
            BASE_REPOSITORY: "class BaseRepository:\n    pass\n",
            OLD_SUB_FOLDER_FILE: "OLD = 1\n",
            THING: "THING = 1\n",
            **{f"{MOVES}/{name}": f"def test_{index}() -> None:\n    pass\n" for index, name in enumerate(MOVED)},
        },
    )
    git(main, "add", "-A", "--", "backend", "tests")
    git(main, "commit", "-q", "-m", "code")
    (main / TICKET_FOLDER / "PLAN.md").write_text(plan_text(TICKET, TASKS), encoding="utf-8")
    assert run(main, "prepare").returncode == 0
    return main


def other_ticket_holds(main: Path, name: str) -> None:
    """Open a second ticket whose approved plan lists ``name``, not created yet."""
    add_ticket(main, OTHER)
    task: Dict[str, JsonValue] = {**TASKS[0], "files": [name]}
    (main / "docs" / "tickets" / OTHER / "PLAN.md").write_text(plan_text(OTHER, [task]), encoding="utf-8")
    assert run(main, "prepare", ticket=OTHER).returncode == 0
