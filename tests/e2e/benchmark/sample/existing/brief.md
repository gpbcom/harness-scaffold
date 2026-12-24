# Change request: monthly totals

The ledger in this repository gives one total over everything it holds. We want to see what one month came to.

Add `Ledger.monthly_total(year: int, month: int) -> int` to `src/ledger/ledger.py`. It returns the sum, in cents, of
the amounts whose day falls in that month of that year, and 0 when there are none.

What the ledger does today stays as it is, and its tests keep passing.
