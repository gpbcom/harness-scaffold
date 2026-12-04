# Graph Report - hscaffold

## Corpus Check
- 45 files · ~1,977 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 144 nodes · 144 edges · 45 communities (1 shown, 44 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SecretMask
- SEException
- HscaffoldCommand
- ExitCode
- LogSetup
- PackageVersion
- VersionFlag

## God Nodes (most connected - your core abstractions)
1. `SecretMask` - 12 edges
2. `HscaffoldCommand` - 11 edges
3. `ExitCode` - 11 edges
4. `SEException` - 10 edges
5. `LogSetup` - 9 edges
6. `ErrorReport` - 8 edges
7. `PackageVersion` - 6 edges
8. `VersionFlag` - 5 edges
9. `SEError` - 4 edges
10. `SEInvalidModelException` - 4 edges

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

## Communities (45 total, 44 thin omitted)

### Community 2 - "SEException"
Cohesion: 0.16
Nodes (3): SEError, SEException, SEInvalidModelException

## Knowledge Gaps
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HscaffoldCommand` connect `HscaffoldCommand` to `SecretMask`, `hscaffold_command.py`, `ExitCode`, `LogSetup`, `PackageVersion`, `VersionFlag`?**
  _High betweenness centrality (0.274) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SecretMask` (e.g. with `HscaffoldCommand` and `ErrorReport`) actually correct?**
  _`SecretMask` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `SecretMask` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Why does `ErrorReport` connect `ExitCode` to `SecretMask`, `hscaffold_command.py`, `HscaffoldCommand`?**
  _High betweenness centrality (0.179) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `HscaffoldCommand` (e.g. with `PackageVersion` and `ErrorReport`) actually correct?**
  _`HscaffoldCommand` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `HscaffoldCommand` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `SecretMask` connect `SecretMask` to `hscaffold_command.py`, `HscaffoldCommand`, `ExitCode`, `LogSetup`?**
  _High betweenness centrality (0.159) - this node is a cross-community bridge._