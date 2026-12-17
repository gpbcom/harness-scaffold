from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import Field

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection


class SampleSection(HarnessSection):
    SECTION: ClassVar[str] = "sample"

    title: str = Field(default="Sample", description="A title, declared first.")
    tags: List[str] = Field(default_factory=list, description="A list of strings.")
    enabled: bool = Field(default=True, description="A boolean.")
    nested: Dict[str, str] = Field(default_factory=dict, description="A nested mapping.")
    description: Optional[str] = Field(default=None, description="Left out when None.")
    alpha: str = Field(default="last", description="Declared last, sorts first by name.")
    token_key: Optional[str] = Field(default=None, description="A secret store entry name.")
