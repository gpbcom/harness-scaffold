from __future__ import annotations

from enum import StrEnum, unique


@unique
class B(StrEnum):
    A = "a"


@unique
class A(StrEnum):
    A = "a"
