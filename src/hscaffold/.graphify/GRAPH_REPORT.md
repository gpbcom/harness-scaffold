# Graph Report - hscaffold

## Corpus Check
- 52 files · ~2,686 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 195 nodes · 209 edges · 50 communities (1 shown, 49 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ExitCode
- HscaffoldCommand
- SecretMask
- runnable_factory.py
- AsyncRunnable
- Runnable
- LogSetup
- VersionFlag
- BaseRunnable

## God Nodes (most connected - your core abstractions)
1. `SecretMask` - 12 edges
2. `HscaffoldCommand` - 11 edges
3. `ExitCode` - 11 edges
4. `SEException` - 10 edges
5. `LogSetup` - 9 edges
6. `AsyncRunnable` - 8 edges
7. `Runnable` - 8 edges
8. `ErrorReport` - 8 edges
9. `PackageVersion` - 6 edges
10. `BaseRunnable` - 6 edges

## Surprising Connections (you probably didn't know these)
- `HscaffoldCommand` --uses--> `ErrorReport`  [INFERRED]
  commands/hscaffold_command.py → terminal/error_report.py
- `HscaffoldCommand` --uses--> `LogSetup`  [INFERRED]
  commands/hscaffold_command.py → terminal/log_setup.py
- `HscaffoldCommand` --uses--> `SecretMask`  [INFERRED]
  commands/hscaffold_command.py → terminal/secret_mask.py
- `HscaffoldCommand` --uses--> `VersionFlag`  [INFERRED]
  commands/hscaffold_command.py → terminal/version_flag.py
- `ErrorReport` --uses--> `ExitCode`  [INFERRED]
  terminal/error_report.py → exceptions/enums.py

## Import Cycles
- None detected.

## Communities (50 total, 49 thin omitted)

### Community 0 - "ExitCode"
Cohesion: 0.10
Nodes (5): SEError, SEException, SEInvalidModelException, ExitCode, ErrorReport

## Knowledge Gaps
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `ExitCode`, `typing`, `SecretMask`, `LogSetup`, `VersionFlag`?**
  _High betweenness centrality (0.180) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SecretMask` (e.g. with `HscaffoldCommand` and `ErrorReport`) actually correct?**
  _`SecretMask` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `ExitCode` be split into smaller, more focused modules?**
  _Cohesion score 0.10256410256410256 - nodes in this community are weakly interconnected._
- **Why does `SecretMask` connect `SecretMask` to `ExitCode`, `HscaffoldCommand`, `typing`, `LogSetup`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HscaffoldCommand` (e.g. with `PackageVersion` and `ErrorReport`) actually correct?**
  _`HscaffoldCommand` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `HscaffoldCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.09057971014492754 - nodes in this community are weakly interconnected._
- **Why does `ErrorReport` connect `ExitCode` to `HscaffoldCommand`, `typing`, `SecretMask`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._