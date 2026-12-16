# Graph Report - spec

## Corpus Check
- 43 files · ~19,542 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 634 nodes · 1028 edges · 42 communities (5 shown, 37 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 38 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SpecTemplateSet
- spec_errors.py
- SpecFolder
- SpecCheck
- SpecIdAllocator
- StructuralCheck
- SpecDocument
- SpecPageCreation
- SpecIdCheck
- SpecKindCatalog
- SpecTree
- SpecNavigationCheck
- IdAllocationLock
- SpecPageNavigation
- SpecCheckReport
- SpecFolderContents
- PageBatchFile
- kinds
- kinds
- PageFileName
- SpecWriteTransaction
- templates

## God Nodes (most connected - your core abstractions)
1. `SpecDocument` - 57 edges
2. `SpecTree` - 43 edges
3. `SpecPageCreation` - 22 edges
4. `SESpecError` - 21 edges
5. `SpecCheck` - 17 edges
6. `SpecIdCheck` - 17 edges
7. `StructuralCheck` - 13 edges
8. `SpecLinkCheck` - 13 edges
9. `SpecNavigationCheck` - 13 edges
10. `SpecFolder` - 13 edges

## Surprising Connections (you probably didn't know these)
- `SpecCheck` --uses--> `PageTemplateSource`  [INFERRED]
  check/check.py → page/template.py
- `SpecCheck` --uses--> `SpecTemplateSet`  [INFERRED]
  check/check.py → template/set.py
- `SpecNavigationCheck` --uses--> `PageTemplateSource`  [INFERRED]
  check/structure/navigation.py → page/template.py
- `SpecTree` --uses--> `RetiredIdRecord`  [INFERRED]
  check/tree/tree.py → id/record.py
- `SpecTree` --uses--> `SpecKindCatalog`  [INFERRED]
  check/tree/tree.py → page/kind/catalog.py

## Import Cycles
- None detected.

## Communities (42 total, 37 thin omitted)

### Community 1 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): PageTemplateSource, TemplateSectionCheck, SpecTemplateSet

### Community 2 - "spec_errors.py"
Cohesion: 0.07
Nodes (19): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable (+11 more)

### Community 21 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 22 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 25 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

## Knowledge Gaps
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SpecTree` connect `SpecTree` to `folder.py`, `SpecTemplateSet`, `SpecCheck`, `SpecIdAllocator`, `StructuralCheck`, `SpecDocument`, `SpecIdCheck`, `SpecKindCatalog`, `.add`, `SpecNavigationCheck`?**
  _High betweenness centrality (0.220) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `StructuralCheck` and `SpecFlowchartCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `folder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05176116838487973 - nodes in this community are weakly interconnected._
- **Why does `SpecPageCreation` connect `SpecPageCreation` to `folder.py`, `SpecTemplateSet`, `SpecFolder`, `SpecIdAllocator`, `SpecKindCatalog`, `IdAllocationLock`, `SpecFolderContents`, `PageBatchFile`, `PageFileName`, `SpecWriteTransaction`?**
  _High betweenness centrality (0.211) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `SpecTree` (e.g. with `StructuralCheck` and `SpecCheck`) actually correct?**
  _`SpecTree` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `SpecTemplateSet` be split into smaller, more focused modules?**
  _Cohesion score 0.05217391304347826 - nodes in this community are weakly interconnected._
- **Why does `SpecDocument` connect `SpecDocument` to `folder.py`, `SpecCheck`, `StructuralCheck`, `SpecIdCheck`, `SpecTree`, `.add`, `SpecNavigationCheck`, `.__init__`, `._ranges`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._