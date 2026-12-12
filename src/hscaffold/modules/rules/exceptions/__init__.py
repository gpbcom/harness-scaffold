from __future__ import annotations

from hscaffold.modules.rules.exceptions.rule_errors import (
    SERuleConfigRefusedError,
    SERuleEnforcerKindUnknownError,
    SERuleEnforcerPathMissingError,
    SERuleError,
    SERuleFileUnreadableError,
    SERuleFileUnwritableError,
    SERuleIndexMalformedError,
    SERuleInputMissingError,
    SERuleModuleOffError,
    SERulePageExistsError,
    SERuleRegistryOrphanError,
    SERuleRegistryUnreadableError,
    SERuleStatementTooLongError,
    SERuleUnknownError,
)

__all__ = [
    "SERuleConfigRefusedError",
    "SERuleEnforcerKindUnknownError",
    "SERuleEnforcerPathMissingError",
    "SERuleError",
    "SERuleFileUnreadableError",
    "SERuleFileUnwritableError",
    "SERuleIndexMalformedError",
    "SERuleInputMissingError",
    "SERuleModuleOffError",
    "SERulePageExistsError",
    "SERuleRegistryOrphanError",
    "SERuleRegistryUnreadableError",
    "SERuleStatementTooLongError",
    "SERuleUnknownError",
]
