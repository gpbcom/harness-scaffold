from __future__ import annotations

from hscaffold.models.ai_adapters.exceptions.adapter_errors import (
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
