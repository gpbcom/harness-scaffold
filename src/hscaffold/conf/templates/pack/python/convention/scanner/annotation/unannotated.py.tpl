from __future__ import annotations

from typing import ClassVar, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class UnannotatedScanner(RuleScanner):
    """Every signature is annotated, ``-> None`` included."""

    RULE: ClassVar[str] = "unannotated"
    TITLE: ClassVar[str] = "unannotated signatures"

    SKIPPED: ClassVar[FrozenSet[str]] = frozenset({"self", "cls"})

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            for node in self.functions(self.parse(path)):
                arguments = node.args
                every = [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs]
                every += [argument for argument in (arguments.vararg, arguments.kwarg) if argument]
                missing = [a.arg for a in every if a.annotation is None and a.arg not in self.SKIPPED]
                if node.returns is None:
                    missing.append("return")
                if missing:
                    found.append(f"{self.where(path, node.lineno)} {node.name} lacks annotations: {', '.join(missing)}")
        return sorted(found)
