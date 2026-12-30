from __future__ import annotations

# Standard library imports
from typing import List, Protocol

# First-party imports
from hscaffold.model.module.spec.mockup.privacy.finding.finding import PrivacyFinding


class ContentScreen(Protocol):
    """What refuses a page that shows real-looking personal data, handed to any capture driver.

    Notes:
        - The engine's privacy scan fits it structurally, so the extension layer imports no module.
    """

    ############################
    # Publicly Exposed Methods #
    ############################

    def scan(self, content: str) -> List[PrivacyFinding]:
        """Find the real-looking personal data of a page.

        Args:
            content (str): The text of the page.

        Returns:
            List[PrivacyFinding]: What was found, empty when the page is clean.
        """
        ...
