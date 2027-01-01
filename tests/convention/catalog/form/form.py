from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuleForm:
    """One form of a rule: the sub-folder of the rule's fixture folder that holds its broken files, and the text its one breach holds."""  # noqa: E501

    name: str
    culprit: str
