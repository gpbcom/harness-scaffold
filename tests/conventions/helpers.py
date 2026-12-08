from __future__ import annotations

from typing import Dict, FrozenSet, Tuple

SOURCE_FOLDER = "src/hscaffold"
TESTS_FOLDER = "tests"
FIXTURES_FOLDER = "tests/conventions/fixtures"
COMMANDS_FOLDER = "src/hscaffold/commands"
FOLDER_LIMIT = 5
# The folders the folder limit covers, as globs from the root: the bootstrap harness (D34) counts a ticket's files with
# them before it plans the ticket, so that its count is the one these tests enforce.
SOURCE_GLOBS: Tuple[str, ...] = ("src",)
TEST_GLOBS: Tuple[str, ...] = ("tests",)
FOLDER_LIMIT_IGNORES: FrozenSet[str] = frozenset({"__init__.py", "conftest.py"})
METHOD_BANNERS: Tuple[str, ...] = ("Internal Helpers Methods", "Publicly Exposed Methods")
# Folders that hold installed, generated or copied code, never read by a rule.
SKIPPED_FOLDERS: FrozenSet[str] = frozenset(
    {".git", ".venv", "node_modules", "__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache", "dist", "build"}
)
# The functions whose signature Python or a third-party base forces to name ``object`` or ``Any`` (D577), by name.
FORCED_ANNOTATIONS: FrozenSet[str] = frozenset(
    {
        "__eq__",  # Python's data model: ``object.__eq__(self, other: object)``.
        "__ne__",  # Python's data model: ``object.__ne__(self, other: object)``.
    }
)
# The folders whose name only happens to start like a sibling's, each with the reason, as paths below
# ``src/hscaffold/`` or ``tests/`` in posix form. The sibling-folder rule leaves them alone: every other pair of sibling
# folders whose names share their first word holds one entity or one operation, and goes in one parent folder.
UNRELATED_SIBLINGS: Dict[str, str] = {
    "models/config/project_management": "The settings of the project-management tool, not a part of the project's.",
    "modules/setup/step_runners": "The runner that performs a step, apart from the step's own folder.",
    "models/interview": "The question catalogue of the interview, apart from the answers and records of interviews.",
}
# The folders below ``src/hscaffold/`` that are about no entity, each with the reason (D580), as paths relative to the
# root in posix form. The entity-folder rule leaves their files alone. Empty until a folder needs it.
NO_ENTITY_FOLDERS: Dict[str, str] = {
    "src/hscaffold/runnables/factories": "The generic base of every factory that builds a runnable, as in SimpleERP.",
}
