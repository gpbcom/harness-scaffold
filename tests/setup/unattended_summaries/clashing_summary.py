from __future__ import annotations

from typing import List

from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.setup.summaries.enums import SummaryGroupKind, SummaryStep
from hscaffold.models.setup.summaries.file_groups.summary_file_group import SummaryFileGroup
from hscaffold.modules.setup.unattended_summaries.unattended_summary import UnattendedSummary


class ClashingSummary(UnattendedSummary):
    """An unattended summary whose two packs both claim ``README.md``."""

    def groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
        return [
            SummaryFileGroup(
                kind=SummaryGroupKind.SKELETON, source=source, step=SummaryStep.LANGUAGES, paths=["README.md"]
            )
            for source in ("python", "typescript")
        ]
