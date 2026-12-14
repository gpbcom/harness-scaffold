from __future__ import annotations

from hscaffold.module.rule.exception.hook_errors import (
    SEHookError,
    SEHookEventUnreadableError,
    SEHookSetUnreadableError,
    SEHookUnknownError,
)
from hscaffold.module.rule.exception.rule_errors import (
    SERuleConfigRefusedError,
    SERuleDefinitionUnreadableError,
    SERuleEnforcerKindUnknownError,
    SERuleEnforcerPathMissingError,
    SERuleEnforcerRunError,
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
    "SEHookError",
    "SEHookEventUnreadableError",
    "SEHookSetUnreadableError",
    "SEHookUnknownError",
    "SERuleConfigRefusedError",
    "SERuleDefinitionUnreadableError",
    "SERuleEnforcerKindUnknownError",
    "SERuleEnforcerPathMissingError",
    "SERuleEnforcerRunError",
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
