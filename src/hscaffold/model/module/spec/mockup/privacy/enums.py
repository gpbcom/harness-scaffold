from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PrivacyKind(StrEnum):
    """Kind of real-looking personal datum a mock-up may show.

    Attributes:
        CARD: A payment card number.
        EMAIL: An email address.
        PHONE: A phone number.
    """

    CARD = "card"
    EMAIL = "email"
    PHONE = "phone"
