# Graph Report - terminal

## Corpus Check
- 5 files · ~1,200 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 58 nodes · 73 edges · 9 communities (0 shown, 9 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ErrorReport
- LogSetup
- VersionFlag
- SecretMask

## God Nodes (most connected - your core abstractions)
1. `SecretMask` - 11 edges
2. `LogSetup` - 8 edges
3. `ErrorReport` - 6 edges
4. `VersionFlag` - 4 edges
5. `Turn an SE exception of the engine into its message on stderr and its exit…` - 1 edges
6. `Create the report. Args: mask (Optional[SecretMask]): Mask to use, a new one…` - 1 edges
7. `Write the cause and the action of an exception on stderr. Args: error…` - 1 edges
8. `Call an application and report an SE exception it raises. Args: application…` - 1 edges
9. `Logging set-up of the engine: one stderr handler on the ``hscaffold`` logger.…` - 1 edges
10. `Create the set-up. Args: environment (Optional[Mapping[str, str]]): Environment…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `ErrorReport` --uses--> `SecretMask`  [INFERRED]
  error_report.py → secret_mask.py
- `LogSetup` --uses--> `SecretMask`  [INFERRED]
  log_setup.py → secret_mask.py

## Import Cycles
- None detected.

## Communities (9 total, 9 thin omitted)

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SecretMask` connect `SecretMask` to `error_report.py`, `ErrorReport`, `LogSetup`, `.filter`, `.__init__`, `.__init__`?**
  _High betweenness centrality (0.508) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `SecretMask` (e.g. with `ErrorReport` and `LogSetup`) actually correct?**
  _`SecretMask` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Why does `LogSetup` connect `LogSetup` to `error_report.py`, `SecretMask`, `.__init__`?**
  _High betweenness centrality (0.346) - this node is a cross-community bridge._
- **Why does `ErrorReport` connect `ErrorReport` to `error_report.py`, `SecretMask`?**
  _High betweenness centrality (0.282) - this node is a cross-community bridge._