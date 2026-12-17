# Graph Report - spec

## Corpus Check
- 43 files · ~18,593 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 605 nodes · 981 edges · 41 communities (5 shown, 36 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 35 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SpecTemplateSet
- spec_errors.py
- SpecPageCreation
- SpecCheck
- SpecTree
- RetiredIdRecord
- SpecDocument
- SpecFolder
- StructuralCheck
- SpecIdCheck
- SpecKindCatalog
- SpecNavigationCheck
- SpecLinkCheck
- SpecFlowchartCheck
- SpecPageNavigation
- SpecCheckReport
- SpecFolderContents
- PageBatchFile
- kinds
- kinds
- templates

## God Nodes (most connected - your core abstractions)
1. `SpecDocument` - 57 edges
2. `SpecTree` - 43 edges
3. `SESpecError` - 21 edges
4. `SpecPageCreation` - 19 edges
5. `SpecCheck` - 17 edges
6. `SpecIdCheck` - 17 edges
7. `SpecNavigationCheck` - 13 edges
8. `SpecLinkCheck` - 13 edges
9. `StructuralCheck` - 13 edges
10. `SpecFolder` - 13 edges

## Surprising Connections (you probably didn't know these)
- `SpecCheck` --uses--> `SpecTemplateSet`  [INFERRED]
  check/check.py → page/template/set.py
- `SpecCheck` --uses--> `PageTemplateSource`  [INFERRED]
  check/check.py → page/template/template.py
- `SpecCheck` --uses--> `SpecTree`  [INFERRED]
  check/check.py → tree/tree.py
- `SpecFlowchartCheck` --uses--> `SpecDocument`  [INFERRED]
  check/structure/page/flowchart.py → tree/document/document.py
- `SpecFlowchartCheck` --uses--> `SpecTree`  [INFERRED]
  check/structure/page/flowchart.py → tree/tree.py

## Import Cycles
- None detected.

## Communities (41 total, 36 thin omitted)

### Community 1 - "SpecTemplateSet"
Cohesion: 0.05
Nodes (3): TemplateSectionCheck, SpecTemplateSet, PageTemplateSource

### Community 2 - "spec_errors.py"
Cohesion: 0.07
Nodes (19): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdLockTimeout, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable (+11 more)

### Community 20 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 21 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 22 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

## Knowledge Gaps
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SpecTree` connect `SpecTree` to `folder.py`, `SpecTemplateSet`, `SpecCheck`, `RetiredIdRecord`, `SpecDocument`, `StructuralCheck`, `SpecIdCheck`, `SpecKindCatalog`, `SpecNavigationCheck`, `SpecLinkCheck`, `SpecFlowchartCheck`?**
  _High betweenness centrality (0.227) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `SpecFlowchartCheck` and `SpecNavigationCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `folder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05446727185857621 - nodes in this community are weakly interconnected._
- **Why does `SpecDocument` connect `SpecDocument` to `folder.py`, `SpecTree`, `StructuralCheck`, `SpecIdCheck`, `SpecNavigationCheck`, `SpecLinkCheck`, `SpecFlowchartCheck`, `.__init__`, `.breadcrumb`?**
  _High betweenness centrality (0.178) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `SpecTree` (e.g. with `SpecCheck` and `SpecFlowchartCheck`) actually correct?**
  _`SpecTree` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `SpecTemplateSet` be split into smaller, more focused modules?**
  _Cohesion score 0.05217391304347826 - nodes in this community are weakly interconnected._
- **Why does `SpecPageCreation` connect `SpecPageCreation` to `folder.py`, `SpecTemplateSet`, `SpecCheck`, `RetiredIdRecord`, `SpecKindCatalog`, `SpecFolderContents`, `PageBatchFile`?**
  _High betweenness centrality (0.167) - this node is a cross-community bridge._