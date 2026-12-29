from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import ClassVar, Iterator, List, Tuple

from tests.convention.base.rule import RuleScanner


class UnitNameScanner(RuleScanner):
    """A duration or a size carries its unit (``timeout_s``, ``width_cols``), a bound is ``<FIELD>_MIN`` or ``_MAX``.

    A name is judged when it holds a duration or size word and is annotated with ``int`` or ``float``. A bound suffix
    is set aside before its unit is looked for: ``WIDTH_COLS_MIN`` is the bound of ``width_cols``. A bound named after
    a field of its file is well named even when that field's name holds ``min`` or ``max``:
    ``CALIBRATION_MIN_TICKETS_MIN`` is the bound of ``calibration_min_tickets``.
    """

    WORDS: ClassVar[Tuple[str, ...]] = (
        "timeout", "interval", "delay", "duration", "wait", "ttl", "elapsed", "size", "width", "height",
    )  # fmt: skip
    UNIT: ClassVar[re.Pattern[str]] = re.compile(
        r"_(s|ms|us|ns|m|h|d|days|bytes|kb|mb|gb|px|chars|cols|lines|rows|items)$", re.IGNORECASE
    )
    BOUND: ClassVar[re.Pattern[str]] = re.compile(r"_(min|max)$", re.IGNORECASE)
    MISPLACED_BOUND: ClassVar[re.Pattern[str]] = re.compile(r"(^|_)(MIN|MAX)_[A-Z0-9]")
    NUMBERS: ClassVar[re.Pattern[str]] = re.compile(r"\b(int|float)\b")

    def _names(self, path: Path) -> Iterator[Tuple[int, str, ast.expr]]:
        for node in ast.walk(self.parse(path)):
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                yield node.lineno, node.target.id, node.annotation
            elif isinstance(node, ast.arg) and node.annotation is not None:
                yield node.lineno, node.arg, node.annotation

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            names = list(self._names(path))
            fields = {other for _, other, _ in names if not other.isupper()}
            for number, name, annotation in names:
                where = f"{self.where(path, number)} {name}"
                field = self.BOUND.sub("", name)
                bound_of_a_field = field != name and field.lower() in fields
                if name.isupper() and not bound_of_a_field and self.MISPLACED_BOUND.search(field):
                    found.append(f"{where} is a bound not named <FIELD>_MIN or <FIELD>_MAX")
                    continue
                bare = self.BOUND.sub("", name).lower()
                numeric = self.NUMBERS.search(ast.unparse(annotation))
                if numeric and any(word in bare for word in self.WORDS) and not self.UNIT.search(bare):
                    found.append(f"{where} is a duration or a size without its unit")
        return sorted(found)
