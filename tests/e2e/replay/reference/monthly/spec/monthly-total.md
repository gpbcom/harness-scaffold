# Monthly total

The ledger gives one total over everything it holds. This page says what one month came to.

## The total of a month

- `Ledger.monthly_total(year: int, month: int) -> int`, in `src/ledger/ledger.py`, returns the sum, in cents, of the amounts whose day falls in that month of that year.
- It returns 0 when there are none.
- What the ledger does today stays as it is, and its tests keep passing.

## Not in this ticket

Totals by category, any change to `add` or `total`, and storage on disk.
