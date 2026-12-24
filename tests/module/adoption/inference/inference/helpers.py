from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.inference.inference.inference import ConventionInference

STATEMENT = "Every service class is named after its entity and ends with Service"
EVIDENCE_PATH = "src/app/customer_service.py"


def a_project(root: Path) -> Path:
    for entity in ("customer", "order"):
        source = root / "src" / "app" / f"{entity}_service.py"
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(f"class {entity.title()}Service:\n    pass\n", encoding="utf-8")
    return root


def a_convention(
    statement: str = STATEMENT, path: str = EVIDENCE_PATH, line: int = 1, status: Optional[str] = None
) -> Dict[str, JsonValue]:
    convention: Dict[str, JsonValue] = {
        "statement": statement,
        "reason": "Every service file holds one class of that shape.",
        "evidence": [{"path": path, "line": line}],
    }
    if status is not None:
        convention["status"] = status
    return convention


def an_extracted_rule(statement: str = "Lines are at most 120 characters.") -> ExtractedRule:
    return ExtractedRule(
        id="AR-01",
        statement=statement,
        origin=ExtractedRuleOrigin.LINTER,
        sources=[RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", read_by="python")],
    )


def a_snapshot(root: Path) -> Dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}


def an_inference(root: Path, executable: Path) -> ConventionInference:
    return ConventionInference(root, ClaudeCodeAdapter(executable=str(executable)), InferenceConfig(timeout_s=60))


def inferred(inference: ConventionInference, rules: Sequence[ExtractedRule] = ()) -> List[ExtractedRule]:
    return asyncio.run(inference.infer(None, rules))
