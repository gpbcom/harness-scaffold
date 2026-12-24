# ledger

A small ledger kept in memory. Amounts are whole cents, each with a category and a day.

```python
from datetime import date

from ledger.ledger import Ledger

ledger = Ledger()
ledger.add(1250, "food", date(2026, 3, 4))
ledger.total()
```

The requirements are in `doc/requirements.md`. Run the tests with `uv run pytest`.
