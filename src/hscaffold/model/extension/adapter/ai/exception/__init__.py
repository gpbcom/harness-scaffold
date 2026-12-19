from __future__ import annotations

from hscaffold.model.extension.adapter.ai.exception.adapter_errors import (
    SEAdapterError,
    SEAdapterHeadlessUnavailable,
    SEAdapterHookEventUnreadable,
    SEAdapterKindUnsupported,
    SEAdapterOutputUnreadable,
    SEAdapterScopeUnsupported,
    SEAdapterTierUnknown,
)

__all__ = [
    "SEAdapterError",
    "SEAdapterHeadlessUnavailable",
    "SEAdapterHookEventUnreadable",
    "SEAdapterKindUnsupported",
    "SEAdapterOutputUnreadable",
    "SEAdapterScopeUnsupported",
    "SEAdapterTierUnknown",
]
