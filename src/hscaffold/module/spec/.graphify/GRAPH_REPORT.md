# Graph Report - spec

## Corpus Check
- 34 files · ~17,709 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 542 nodes · 891 edges · 38 communities (4 shown, 34 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 26 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- spec_errors.py
- SpecPageCreation
- SpecFolder
- SpecPageTemplate
- SpecTree
- SpecCheck
- StructuralCheck
- SpecDocument
- SpecPageNavigation
- SpecIdCheck
- SpecIdAllocator
- SpecKindCatalog
- SpecLinkCheck
- SpecNavigationCheck
- SpecFlowchartCheck
- SpecFlow
- kinds
- kinds
- templates

## God Nodes (most connected - your core abstractions)
1. `SpecDocument` - 57 edges
2. `SpecTree` - 42 edges
3. `SESpecError` - 20 edges
4. `SpecCheck` - 19 edges
5. `SpecPageCreation` - 19 edges
6. `SpecPageTemplate` - 18 edges
7. `SpecIdCheck` - 17 edges
8. `SpecNavigationCheck` - 13 edges
9. `SpecLinkCheck` - 13 edges
10. `StructuralCheck` - 13 edges

## Surprising Connections (you probably didn't know these)
- `SpecCheck` --uses--> `SpecPageTemplate`  [INFERRED]
  check/check.py → page/template/template.py
- `SpecCheck` --uses--> `SpecTree`  [INFERRED]
  check/check.py → tree/tree.py
- `SpecFlowchartCheck` --uses--> `SpecDocument`  [INFERRED]
  check/structure/page/flowchart.py → tree/document/document.py
- `SpecFlowchartCheck` --uses--> `SpecTree`  [INFERRED]
  check/structure/page/flowchart.py → tree/tree.py
- `SpecNavigationCheck` --uses--> `SpecPageTemplate`  [INFERRED]
  check/structure/page/navigation.py → page/template/template.py

## Import Cycles
- None detected.

## Communities (38 total, 34 thin omitted)

### Community 1 - "spec_errors.py"
Cohesion: 0.07
Nodes (18): SESpecContentsUnparsable, SESpecError, SESpecFolderForeignFile, SESpecFolderInvalid, SESpecFolderMissing, SESpecIdRecordUnreadable, SESpecKindCatalogUnreadable, SESpecKindUnknown (+10 more)

### Community 18 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 19 - "kinds"
Cohesion: 0.20
Nodes (9): kinds, code, digits, folder, icon, owner, prefix, section (+1 more)

### Community 20 - "templates"
Cohesion: 0.25
Nodes (7): templates, file, id, kind, required-sections, target, version

## Knowledge Gaps
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SpecTree` connect `SpecTree` to `folder.py`, `SpecPageTemplate`, `SpecCheck`, `StructuralCheck`, `SpecDocument`, `SpecIdCheck`, `SpecKindCatalog`, `SpecLinkCheck`, `SpecNavigationCheck`, `SpecFlowchartCheck`?**
  _High betweenness centrality (0.223) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SpecDocument` (e.g. with `SpecFlowchartCheck` and `SpecNavigationCheck`) actually correct?**
  _`SpecDocument` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `folder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.060939060939060936 - nodes in this community are weakly interconnected._
- **Why does `SpecDocument` connect `SpecDocument` to `folder.py`, `SpecTree`, `StructuralCheck`, `SpecIdCheck`, `SpecLinkCheck`, `SpecNavigationCheck`, `SpecFlowchartCheck`, `.__init__`, `._anchor`, `.breadcrumb`?**
  _High betweenness centrality (0.204) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `SpecTree` (e.g. with `SpecCheck` and `SpecFlowchartCheck`) actually correct?**
  _`SpecTree` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `spec_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07179487179487179 - nodes in this community are weakly interconnected._
- **Why does `SpecPageTemplate` connect `SpecPageTemplate` to `folder.py`, `SpecPageCreation`, `SpecFolder`, `SpecTree`, `SpecCheck`, `SpecNavigationCheck`?**
  _High betweenness centrality (0.181) - this node is a cross-community bridge._