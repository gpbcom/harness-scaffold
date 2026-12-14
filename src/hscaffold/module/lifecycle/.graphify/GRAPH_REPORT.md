# Graph Report - lifecycle

## Corpus Check
- 22 files · ~10,295 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 376 nodes · 593 edges · 23 communities (1 shown, 22 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Upgrade
- Uninstall
- Doctor
- merge/merge.py
- UpgradeDiff
- LifecycleFlow
- ScopeRender
- Toolset
- lifecycle_errors.py
- MergeScreen
- DiagnosticPrinter
- PreviewScreen
- BackupFolder

## God Nodes (most connected - your core abstractions)
1. `Upgrade` - 20 edges
2. `Uninstall` - 18 edges
3. `Doctor` - 14 edges
4. `Toolset` - 13 edges
5. `LifecycleFlow` - 12 edges
6. `SELifecycleError` - 9 edges
7. `MergeScreen` - 9 edges
8. `PreviewScreen` - 9 edges
9. `UpgradeDiff` - 9 edges
10. `ScopeRender` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Uninstall` --uses--> `BackupFolder`  [INFERRED]
  uninstall/uninstall.py → backup/folder.py
- `Upgrade` --uses--> `BackupFolder`  [INFERRED]
  upgrade/upgrade.py → backup/folder.py
- `Doctor` --uses--> `Toolset`  [INFERRED]
  doctor/doctor.py → toolset/toolset.py
- `Upgrade` --uses--> `MergeScreen`  [INFERRED]
  upgrade/upgrade.py → preview/merge.py
- `Uninstall` --uses--> `PreviewScreen`  [INFERRED]
  uninstall/uninstall.py → preview/screen.py

## Import Cycles
- None detected.

## Communities (23 total, 22 thin omitted)

### Community 9 - "lifecycle_errors.py"
Cohesion: 0.16
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

## Knowledge Gaps
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `UpgradeDiff`, `LifecycleFlow`, `ScopeRender`, `Toolset`, `MergeScreen`, `PreviewScreen`, `BackupFolder`?**
  _High betweenness centrality (0.369) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `Upgrade` (e.g. with `BackupFolder` and `MergeScreen`) actually correct?**
  _`Upgrade` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.060718252499074414 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `PreviewScreen`, `BackupFolder`, `LifecycleFlow`?**
  _High betweenness centrality (0.186) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Upgrade` be split into smaller, more focused modules?**
  _Cohesion score 0.08534850640113797 - nodes in this community are weakly interconnected._
- **Why does `Doctor` connect `Doctor` to `upgrade.py`, `Toolset`, `DiagnosticPrinter`, `LifecycleFlow`?**
  _High betweenness centrality (0.185) - this node is a cross-community bridge._