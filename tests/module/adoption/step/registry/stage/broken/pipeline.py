from __future__ import annotations

import hscaffold_absent_module  # type: ignore[import-not-found]  # noqa: F401


class BrokenStep:
    """A class in the module of the stage ``PIPELINE`` whose module imports one that does not exist."""
