# Graph Report - lifecycle

## Corpus Check
- 18 files · ~7,325 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 270 nodes · 434 edges · 18 communities (1 shown, 17 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Uninstall
- Toolset
- Upgrade
- Doctor
- UpgradeDiff
- lifecycle_errors.py
- DiagnosticPrinter
- PreviewScreen
- BackupFolder

## God Nodes (most connected - your core abstractions)
1. `Uninstall` - 18 edges
2. `Upgrade` - 15 edges
3. `Toolset` - 13 edges
4. `Doctor` - 12 edges
5. `SELifecycleError` - 9 edges
6. `UpgradeDiff` - 9 edges
7. `PreviewScreen` - 8 edges
8. `DiagnosticPrinter` - 7 edges
9. `BackupFolder` - 6 edges
10. `ScopeRender` - 6 edges

## Surprising Connections (you probably didn't know these)
- `Uninstall` --uses--> `BackupFolder`  [INFERRED]
  uninstalls/uninstall.py → backups/backup_folder.py
- `Upgrade` --uses--> `BackupFolder`  [INFERRED]
  upgrades/upgrade.py → backups/backup_folder.py
- `Doctor` --uses--> `Toolset`  [INFERRED]
  doctors/doctor.py → toolsets/toolset.py
- `Uninstall` --uses--> `PreviewScreen`  [INFERRED]
  uninstalls/uninstall.py → previews/preview_screen.py
- `Upgrade` --uses--> `PreviewScreen`  [INFERRED]
  upgrades/upgrade.py → previews/preview_screen.py

## Import Cycles
- None detected.

## Communities (18 total, 17 thin omitted)

### Community 6 - "lifecycle_errors.py"
Cohesion: 0.14
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Upgrade` connect `Upgrade` to `upgrade.py`, `Toolset`, `UpgradeDiff`, `PreviewScreen`, `BackupFolder`?**
  _High betweenness centrality (0.379) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Uninstall` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Uninstall` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `upgrade.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07456140350877193 - nodes in this community are weakly interconnected._
- **Why does `Uninstall` connect `Uninstall` to `upgrade.py`, `BackupFolder`, `PreviewScreen`?**
  _High betweenness centrality (0.250) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Upgrade` (e.g. with `BackupFolder` and `PreviewScreen`) actually correct?**
  _`Upgrade` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Uninstall` be split into smaller, more focused modules?**
  _Cohesion score 0.08819345661450925 - nodes in this community are weakly interconnected._
- **Why does `Toolset` connect `Toolset` to `upgrade.py`, `Upgrade`, `Doctor`?**
  _High betweenness centrality (0.250) - this node is a cross-community bridge._