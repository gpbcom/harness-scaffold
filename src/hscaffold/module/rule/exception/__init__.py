from __future__ import annotations

from hscaffold.module.rule.exception.rule_errors import (
    SERuleConfigRefusedError,
    SERuleDefinitionUnreadableError,
    SERuleEnforcerKindUnknownError,
    SERuleEnforcerPathMissingError,
    SERuleEnforcerRunError,
    SERuleError,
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
    "SERuleDefinitionUnreadableError",
    "SERuleEnforcerKindUnknownError",
    "SERuleEnforcerPathMissingError",
    "SERuleEnforcerRunError",
    "SERuleError",
    "SERuleIndexMalformedError",
    "SERuleInputMissingError",
    "SERuleModuleOffError",
    "SERulePageExistsError",
    "SERuleRegistryOrphanError",
    "SERuleRegistryUnreadableError",
    "SERuleStatementTooLongError",
    "SERuleUnknownError",
]
