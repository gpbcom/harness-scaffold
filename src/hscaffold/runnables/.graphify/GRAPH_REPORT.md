# Graph Report - runnables

## Corpus Check
- 6 files · ~700 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 52 nodes · 64 edges · 7 communities (0 shown, 7 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- runnable_factory.py
- AsyncRunnable
- Runnable
- BaseRunnable

## God Nodes (most connected - your core abstractions)
1. `AsyncRunnable` - 8 edges
2. `Runnable` - 8 edges
3. `BaseRunnable` - 6 edges
4. `RunnableFactory` - 6 edges
5. `An asynchronous unit of work with an ``initialize``, ``run`` and ``close``…` - 1 edges
6. `Create the runnable. Args: logger (Optional[Logger]): Logger to use. A logger…` - 1 edges
7. `Acquire what the work needs.` - 1 edges
8. `Release everything, safely after a failed or partial ``initialize``.` - 1 edges
9. `Initialise, run and close, closing whatever happens. Raises: Exception:…` - 1 edges
10. `The base class of ``Runnable`` and ``AsyncRunnable``, which holds their logger.…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `AsyncRunnable` --inherits--> `BaseRunnable`  [EXTRACTED]
  async_runnable.py → base_runnable.py
- `Runnable` --inherits--> `BaseRunnable`  [EXTRACTED]
  runnable.py → base_runnable.py

## Import Cycles
- None detected.

## Communities (7 total, 7 thin omitted)

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AsyncRunnable` connect `AsyncRunnable` to `BaseRunnable`, `async_runnable.py`?**
  _High betweenness centrality (0.366) - this node is a cross-community bridge._
- **Why does `Runnable` connect `Runnable` to `BaseRunnable`, `async_runnable.py`?**
  _High betweenness centrality (0.366) - this node is a cross-community bridge._
- **Why does `BaseRunnable` connect `BaseRunnable` to `AsyncRunnable`, `Runnable`?**
  _High betweenness centrality (0.299) - this node is a cross-community bridge._