# Graph Report - lifecycle

## Corpus Check
- 19 files · ~8,216 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 304 nodes · 482 edges · 20 communities (1 shown, 19 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Uninstall
- Doctor
- Upgrade
- UpgradeDiff
- LifecycleFlow
- typing
- Toolset
- ScopeRender
- DiagnosticPrinter
- PreviewScreen
- BackupFolder

## God Nodes (most connected - your core abstractions)
1. `Uninstall` - 18 edges
2. `Doctor` - 14 edges
3. `Upgrade` - 14 edges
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

### Community 6 - "typing"
Cohesion: 0.14
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `doctor.py`, `UpgradeDiff`, `LifecycleFlow`, `Toolset`, `ScopeRender`, `PreviewScreen`, `BackupFolder`?**
  _High betweenness centrality (0.327) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `doctor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06586538461538462 - nodes in this community are weakly interconnected._
- **Why does `Doctor` connect `Doctor` to `doctor.py`, `DiagnosticPrinter`, `LifecycleFlow`, `Toolset`?**
  _High betweenness centrality (0.237) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Doctor` (e.g. with `DiagnosticPrinter` and `Toolset`) actually correct?**
  _`Doctor` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Uninstall` be split into smaller, more focused modules?**
  _Cohesion score 0.09047619047619047 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `doctor.py`, `PreviewScreen`, `BackupFolder`, `LifecycleFlow`?**
  _High betweenness centrality (0.230) - this node is a cross-community bridge._