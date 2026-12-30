# 🎫 T1.03: The total of a month

## 🗺️ Roadmap

- Phase: [Phase 1: reference](../../specs/00-vision/roadmap/phases/p1-reference.md#s1)
- Sprint: S1
- Epic: none
- Where: src/ledger/, test/
- Prerequisites: none

## 📦 What it delivers

`Ledger.monthly_total(year: int, month: int) -> int`, the sum in cents of the amounts of one month.

## 📚 Specifications

- [Monthly total](../../specs/monthly-total.md)

## ✅ Acceptance criteria

- `monthly_total` sums the amounts of one month of one year, and returns 0 when there are none.
- Amounts of other months and of the same month of another year are left out.
- The tests the ledger has today keep passing.

## 🚫 Out of scope

Totals by category, any change to `add` or `total`, and storage on disk.

## 🤔 Assumptions

- `doc/requirements.md` says that in the monthly review the balance is what came in during the month, refunds left out. The request asks for the sum of the amounts of the month, so negative amounts are summed too.
