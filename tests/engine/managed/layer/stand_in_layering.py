from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from hscaffold.engine.managed.layer.base import PackLayering
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy


class StandInLayering(PackLayering[Tuple[str, Dict[str, str]]]):
    """A pack that is a name and texts by key, the texts that start with ``control`` being protected."""

    def items(self, pack: Tuple[str, Dict[str, str]], origin: str) -> List[PackItem]:
        return [
            PackItem.model_validate({"key": key, "fields": {"text": text}, "origin": origin})
            for key, text in pack[1].items()
        ]

    def policy(self, base: Sequence[PackItem]) -> LayerPolicy:
        return LayerPolicy(
            operations=[LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.CHANGE, LayerOperation.REMOVE],
            settings=["text"],
            protected=[
                item.key for item in base if str(item.serialize_fields(item.fields)["text"]).startswith("control")
            ],
        )

    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> Tuple[str, Dict[str, str]]:
        return extension.name, {item.key: str(item.serialize_fields(item.fields)["text"]) for item in items}
