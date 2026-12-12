# Graph Report - lifecycle

## Corpus Check
- 19 files · ~7,741 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 296 nodes · 471 edges · 20 communities (1 shown, 19 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95529a80`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Uninstall
- Doctor
- Upgrade
- UpgradeDiff
- LifecycleFlow
- lifecycle_errors.py
- Toolset
- ScopeRender
- DiagnosticPrinter
- PreviewScreen
- BackupFolder

## God Nodes (most connected - your core abstractions)
1. `Uninstall` - 18 edges
2. `Upgrade` - 14 edges
3. `Doctor` - 13 edges
4. `Toolset` - 13 edges
5. `LifecycleFlow` - 12 edges
6. `SELifecycleError` - 9 edges
7. `PreviewScreen` - 9 edges
8. `UpgradeDiff` - 9 edges
9. `DiagnosticPrinter` - 8 edges
10. `ScopeRender` - 7 edges

## Surprising Connections (you probably didn't know these)
- `Uninstall` --uses--> `BackupFolder`  [INFERRED]
  uninstall/uninstall.py → backup/folder.py
- `Upgrade` --uses--> `BackupFolder`  [INFERRED]
  upgrade/upgrade.py → backup/folder.py
- `Doctor` --uses--> `Toolset`  [INFERRED]
  doctor/doctor.py → toolset/toolset.py
- `Uninstall` --uses--> `PreviewScreen`  [INFERRED]
  uninstall/uninstall.py → preview/screen.py
- `Upgrade` --uses--> `PreviewScreen`  [INFERRED]
  upgrade/upgrade.py → preview/screen.py

## Import Cycles
- None detected.

## Communities (20 total, 19 thin omitted)

### Community 6 - "lifecycle_errors.py"
Cohesion: 0.15
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `UpgradeDiff`, `LifecycleFlow`, `Toolset`, `ScopeRender`, `PreviewScreen`, `BackupFolder`?**
  _High betweenness centrality (0.335) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07562136435748282 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `PreviewScreen`, `BackupFolder`, `LifecycleFlow`?**
  _High betweenness centrality (0.236) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Upgrade` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Upgrade` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Uninstall` be split into smaller, more focused modules?**
  _Cohesion score 0.09047619047619047 - nodes in this community are weakly interconnected._
- **Why does `LifecycleFlow` connect `LifecycleFlow` to `upgrade.py`, `Uninstall`, `Doctor`, `Upgrade`?**
  _High betweenness centrality (0.231) - this node is a cross-community bridge._