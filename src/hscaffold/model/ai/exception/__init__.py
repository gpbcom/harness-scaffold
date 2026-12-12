from __future__ import annotations

from hscaffold.model.ai.exception.adapter_errors import (
    SEAdapterError,
    SEAdapterHeadlessUnavailable,
    SEAdapterKindUnsupported,
    SEAdapterOutputUnreadable,
    SEAdapterScopeUnsupported,
    SEAdapterTierUnknown,
)

__all__ = [
    "SEAdapterError",
    "SEAdapterHeadlessUnavailable",
    "SEAdapterKindUnsupported",
    "SEAdapterOutputUnreadable",
    "SEAdapterScopeUnsupported",
    "SEAdapterTierUnknown",
]
