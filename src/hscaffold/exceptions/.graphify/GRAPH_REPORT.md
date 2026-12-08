# Graph Report - exceptions

## Corpus Check
- 3 files · ~333 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 24 nodes · 28 edges · 5 communities (0 shown, 5 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ExitCode
- SEException
- base_exceptions.py
- SEError

## God Nodes (most connected - your core abstractions)
1. `SEException` - 9 edges
2. `ExitCode` - 8 edges
3. `SEError` - 4 edges
4. `SEInvalidModelException` - 4 edges
5. `Root of every exception of the engine. Attributes: EXIT_CODE…` - 1 edges
6. `Create one exception from its cause and its action. Args: cause (str): One…` - 1 edges
7. `Return the exit code of this exception. Returns: ExitCode: The ``EXIT_CODE`` of…` - 1 edges
8. `Return the cause and the action, one sentence per line. Returns: str: The…` - 1 edges
9. `Base of every error family ``SE<Domain>Error``, a failed run or check.…` - 1 edges
10. `Base of every ``SEInvalid<Model>Exception``, an invalid configuration or input.…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `SEException` --uses--> `ExitCode`  [INFERRED]
  base_exceptions.py → enums.py
- `SEError` --uses--> `ExitCode`  [INFERRED]
  base_exceptions.py → enums.py
- `SEInvalidModelException` --uses--> `ExitCode`  [INFERRED]
  base_exceptions.py → enums.py

## Import Cycles
- None detected.

## Communities (5 total, 5 thin omitted)

## Knowledge Gaps
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEException` connect `SEException` to `ExitCode`, `base_exceptions.py`, `SEError`?**
  _High betweenness centrality (0.460) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `ExitCode` (e.g. with `SEError` and `SEException`) actually correct?**
  _`ExitCode` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Why does `ExitCode` connect `ExitCode` to `SEException`, `base_exceptions.py`, `SEError`?**
  _High betweenness centrality (0.373) - this node is a cross-community bridge._
- **Why does `SEError` connect `SEError` to `ExitCode`, `SEException`, `base_exceptions.py`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._