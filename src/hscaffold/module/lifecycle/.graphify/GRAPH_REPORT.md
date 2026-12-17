# Graph Report - lifecycle

## Corpus Check
- 22 files · ~9,833 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 358 nodes · 557 edges · 23 communities (1 shown, 22 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Upgrade
- Uninstall
- Doctor
- UpgradeDiff
- ScopeRender
- LifecycleFlow
- UpgradeMerge
- lifecycle_errors.py
- MergeScreen
- DiagnosticPrinter
- PreviewScreen
- BackupFolder

## God Nodes (most connected - your core abstractions)
1. `Upgrade` - 19 edges
2. `Uninstall` - 18 edges
3. `Doctor` - 13 edges
4. `LifecycleFlow` - 12 edges
5. `SELifecycleError` - 9 edges
6. `UpgradeDiff` - 9 edges
7. `UpgradeMerge` - 9 edges
8. `PreviewScreen` - 9 edges
9. `DiagnosticPrinter` - 8 edges
10. `MergeScreen` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Uninstall` --uses--> `BackupFolder`  [INFERRED]
  uninstall/uninstall.py → backup/backup.py
- `Upgrade` --uses--> `BackupFolder`  [INFERRED]
  upgrade/upgrade.py → backup/backup.py
- `Uninstall` --uses--> `PreviewScreen`  [INFERRED]
  uninstall/uninstall.py → upgrade/preview/preview.py
- `Doctor` --inherits--> `LifecycleFlow`  [EXTRACTED]
  doctor/doctor.py → flow.py
- `Uninstall` --inherits--> `LifecycleFlow`  [EXTRACTED]
  uninstall/uninstall.py → flow.py

## Import Cycles
- None detected.

## Communities (23 total, 22 thin omitted)

### Community 8 - "lifecycle_errors.py"
Cohesion: 0.15
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

## Knowledge Gaps
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `UpgradeDiff`, `ScopeRender`, `LifecycleFlow`, `UpgradeMerge`, `PreviewScreen`, `BackupFolder`?**
  _High betweenness centrality (0.399) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Upgrade` (e.g. with `BackupFolder` and `UpgradeDiff`) actually correct?**
  _`Upgrade` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.056049213943950786 - nodes in this community are weakly interconnected._
- **Why does `LifecycleFlow` connect `LifecycleFlow` to `upgrade.py`, `Upgrade`, `Uninstall`, `Doctor`?**
  _High betweenness centrality (0.249) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Upgrade` be split into smaller, more focused modules?**
  _Cohesion score 0.08232118758434548 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `PreviewScreen`, `BackupFolder`, `LifecycleFlow`?**
  _High betweenness centrality (0.198) - this node is a cross-community bridge._