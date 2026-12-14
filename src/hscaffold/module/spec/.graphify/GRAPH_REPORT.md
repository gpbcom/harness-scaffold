# Graph Report - spec

## Corpus Check
- 26 files · ~11,053 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 370 nodes · 541 edges · 25 communities (4 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 15 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- folder.py
- SpecTemplateSet
- spec_errors.py
- SpecFolder
- SpecPageCreation
- SpecKindCatalog
- SpecIdAllocator
- SpecPageNavigation
- IdAllocationLock
- SpecFolderContents
- PageBatchFile
- kinds
- PageFileName
- SpecWriteTransaction
- templates

## God Nodes (most connected - your core abstractions)
1. `SpecPageCreation` - 24 edges
2. `SESpecError` - 19 edges
3. `SpecFolder` - 15 edges
4. `SpecTemplateSet` - 11 edges
5. `SpecIdAllocator` - 10 edges
6. `IdAllocationLock` - 9 edges
7. `RetiredIdRecord` - 9 edges
8. `SpecKindCatalog` - 9 edges
9. `kinds` - 9 edges
10. `SpecPageNavigation` - 9 edges

## Surprising Connections (you probably didn't know these)
- `SpecFolder` --uses--> `TemplateSectionCheck`  [INFERRED]
  folder/folder.py → template/section/check.py
- `SpecFolder` --uses--> `SpecTemplateSet`  [INFERRED]
  folder/folder.py → template/set.py
- `SpecPageCreation` --uses--> `SpecIdAllocator`  [INFERRED]
  page/creation.py → id/allocator.py
- `SpecPageCreation` --uses--> `IdAllocationLock`  [INFERRED]
  page/creation.py → id/lock.py
- `SpecPageCreation` --uses--> `RetiredIdRecord`  [INFERRED]
  page/creation.py → id/record.py

## Import Cycles
- None detected.

## Communities (25 total, 21 thin omitted)

### Community 1 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): PageTemplateSource, TemplateSectionCheck, SpecTemplateSet

### Community 2 - "spec_errors.py"
Cohesion: 0.08
Nodes (17): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+9 more)

### Community 11 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 15 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SpecPageCreation` connect `SpecPageCreation` to `folder.py`, `SpecTemplateSet`, `SpecKindCatalog`, `SpecIdAllocator`, `SpecPageNavigation`, `IdAllocationLock`, `SpecFolderContents`, `PageBatchFile`, `PageFileName`, `SpecWriteTransaction`?**
  _High betweenness centrality (0.404) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `SpecPageCreation` (e.g. with `SpecIdAllocator` and `IdAllocationLock`) actually correct?**
  _`SpecPageCreation` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `folder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05098934550989345 - nodes in this community are weakly interconnected._
- **Why does `PageTemplateSource` connect `SpecTemplateSet` to `folder.py`, `SpecPageCreation`?**
  _High betweenness centrality (0.174) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `SpecFolder` (e.g. with `TemplateSectionCheck` and `SpecTemplateSet`) actually correct?**
  _`SpecFolder` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `SpecTemplateSet` be split into smaller, more focused modules?**
  _Cohesion score 0.05180388529139685 - nodes in this community are weakly interconnected._
- **Why does `SpecFolder` connect `SpecFolder` to `folder.py`, `SpecTemplateSet`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._