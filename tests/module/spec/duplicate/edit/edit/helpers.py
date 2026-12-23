from __future__ import annotations

from pathlib import Path
from typing import Dict

from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.module.spec.tree.tree import SpecTree

CAPABILITY = "02-functional/f04-specifications"
OTHER_CAPABILITY = "02-functional/f05-reports"
KEPT = f"{CAPABILITY}/data/e-f4-01-customer.md"
MERGED = f"{CAPABILITY}/data/e-f4-02-customers.md"
USE_CASE = f"{CAPABILITY}/use-cases/uc-f4-01-buy.md"
OTHER_USE_CASE = f"{OTHER_CAPABILITY}/use-cases/uc-f5-01-report.md"


def a_tree(root: Path, pages: Dict[str, str]) -> SpecTree:
    for relative, text in pages.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    tree = SpecTree(root)
    for path in tree.paths():
        tree.add(path)
    return tree


def a_pair(first: str = KEPT, second: str = MERGED, second_id: str = "E-F4-02") -> DuplicatePair:
    return DuplicatePair(
        kind=DuplicateKind.ENTITY,
        first=first,
        second=second,
        first_id="E-F4-01",
        second_id=second_id,
        reasons=[DuplicateReason.NAME],
    )


def the_two_entities() -> Dict[str, str]:
    return {
        KEPT: "# E-F4-01 Customer\n\nSomeone who buys.\n",
        MERGED: "# E-F4-02 Customers\n\nSee [E-F4-01](e-f4-01-customer.md) and [itself](e-f4-02-customers.md).\n",
    }
