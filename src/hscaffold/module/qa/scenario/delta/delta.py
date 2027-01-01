from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Mapping, Optional, Set

# First-party imports
from hscaffold.model.module.qa.release.delta.delta import ReleaseDelta
from hscaffold.model.module.qa.release.manifest.manifest import ReleaseManifest


class ReleaseDeltaBuilder:
    """Compute the delta of a release against the previous one.

    Attributes:
        logger (Logger): The logger of the builder.

    Notes:
        - It only computes and never reads a file.
        - **No specification text is logged**, only counts.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalise(self, text: str) -> str:
        """Return a text with its Windows line endings replaced by Unix ones.

        Args:
            text (str): The text.

        Returns:
            str: The normalised text.
        """
        return text.replace("\r\n", "\n")

    def _is_changed(self, spec_id: str, current_texts: Mapping[str, str], previous_texts: Mapping[str, str]) -> bool:
        """Tell whether a specification changed between two releases.

        Args:
            spec_id (str): The specification ID.
            current_texts (Mapping[str, str]): The texts of the current release.
            previous_texts (Mapping[str, str]): The texts of the previous release.

        Returns:
            bool: True when either text is missing or the normalised texts differ.
        """
        if spec_id not in current_texts or spec_id not in previous_texts:
            self.logger.debug("A text is missing for a specification, which counts as changed.")
            return True
        return self._normalise(current_texts[spec_id]) != self._normalise(previous_texts[spec_id])

    ############################
    # Publicly Exposed Methods #
    ############################

    def build(
        self,
        current: ReleaseManifest,
        previous: Optional[ReleaseManifest],
        current_texts: Mapping[str, str],
        previous_texts: Mapping[str, str],
    ) -> ReleaseDelta:
        """Compute the delta of a release against the previous one.

        Args:
            current (ReleaseManifest): The manifest of the release.
            previous (Optional[ReleaseManifest]): The manifest of the previous release, None for the first.
            current_texts (Mapping[str, str]): The specification texts of the release, by ID.
            previous_texts (Mapping[str, str]): The specification texts of the previous release, by ID.

        Returns:
            ReleaseDelta: The delta.
        """
        later = {entry.key for entry in current.later}
        delivered = [spec_id for spec_id in current.delivers if spec_id not in later]
        not_yet_delivered = [entry.key for entry in current.later]
        if previous is None:
            self.logger.debug("No previous release: everything delivered is added.")
            delta = ReleaseDelta(release=current.release, added=delivered, not_yet_delivered=not_yet_delivered)
        else:
            before: Set[str] = set(previous.delivers)
            added = [spec_id for spec_id in delivered if spec_id not in before]
            changed: List[str] = []
            unchanged: List[str] = []
            for spec_id in delivered:
                if spec_id not in before:
                    continue
                if self._is_changed(spec_id, current_texts, previous_texts):
                    changed.append(spec_id)
                else:
                    unchanged.append(spec_id)
            delta = ReleaseDelta(
                release=current.release,
                previous=previous.release,
                added=added,
                changed=changed,
                unchanged=unchanged,
                not_yet_delivered=not_yet_delivered,
            )
        self.logger.info(
            "Delta computed: %d added, %d changed, %d unchanged, %d not yet delivered.",
            len(delta.added),
            len(delta.changed),
            len(delta.unchanged),
            len(delta.not_yet_delivered),
        )
        return delta
