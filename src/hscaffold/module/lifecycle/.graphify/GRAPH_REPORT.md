# Graph Report - lifecycle

## Corpus Check
- 18 files · ~9,437 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 324 nodes · 518 edges · 19 communities (1 shown, 18 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Upgrade
- Doctor
- Uninstall
- UpgradePreview
- ScopeRender
- UpgradeDiff
- LifecycleFlow
- lifecycle_errors.py
- BackupFolder

## God Nodes (most connected - your core abstractions)
1. `Upgrade` - 23 edges
2. `Uninstall` - 18 edges
3. `Doctor` - 15 edges
4. `UpgradePreview` - 13 edges
5. `LifecycleFlow` - 12 edges
6. `UpgradeDiff` - 9 edges
7. `SELifecycleError` - 8 edges
8. `ScopeRender` - 8 edges
9. `BackupFolder` - 6 edges
10. `SELifecycleBackupFailed` - 3 edges

## Surprising Connections (you probably didn't know these)
- `Uninstall` --uses--> `BackupFolder`  [INFERRED]
  uninstall/uninstall.py → backup/backup.py
- `Upgrade` --uses--> `BackupFolder`  [INFERRED]
  upgrade/upgrade.py → backup/backup.py
- `Uninstall` --uses--> `UpgradePreview`  [INFERRED]
  uninstall/uninstall.py → upgrade/preview/preview.py
- `Doctor` --inherits--> `LifecycleFlow`  [EXTRACTED]
  doctor/doctor.py → flow.py
- `Uninstall` --inherits--> `LifecycleFlow`  [EXTRACTED]
  uninstall/uninstall.py → flow.py

## Import Cycles
- None detected.

## Communities (19 total, 18 thin omitted)

### Community 8 - "lifecycle_errors.py"
Cohesion: 0.15
Nodes (6): SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

## Knowledge Gaps
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `UpgradePreview`, `ScopeRender`, `UpgradeDiff`, `LifecycleFlow`, `BackupFolder`?**
  _High betweenness centrality (0.474) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Upgrade` (e.g. with `BackupFolder` and `UpgradeDiff`) actually correct?**
  _`Upgrade` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05754475703324808 - nodes in this community are weakly interconnected._
- **Why does `LifecycleFlow` connect `LifecycleFlow` to `upgrade.py`, `Upgrade`, `Doctor`, `Uninstall`?**
  _High betweenness centrality (0.282) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `UpgradePreview`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Upgrade` be split into smaller, more focused modules?**
  _Cohesion score 0.06745098039215686 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `BackupFolder`, `UpgradePreview`, `LifecycleFlow`?**
  _High betweenness centrality (0.229) - this node is a cross-community bridge._