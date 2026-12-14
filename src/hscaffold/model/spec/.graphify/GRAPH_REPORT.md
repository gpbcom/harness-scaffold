# Graph Report - spec

## Corpus Check
- 19 files · ~3,699 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 179 nodes · 256 edges · 20 communities (4 shown, 16 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SpecKind
- SpecTemplate
- SEInvalidSpecKindException
- SpecId
- SEInvalidSpecTemplateException
- SpecPageRequest
- SEInvalidSpecIdException
- SpecOwnerKind
- SEInvalidSpecPageRequestException

## God Nodes (most connected - your core abstractions)
1. `SpecKind` - 16 edges
2. `SEInvalidSpecKindException` - 11 edges
3. `SpecTemplate` - 11 edges
4. `SpecId` - 10 edges
5. `SEInvalidSpecTemplateException` - 9 edges
6. `SEInvalidSpecIdException` - 7 edges
7. `SpecPageRequest` - 7 edges
8. `SpecOwnerKind` - 6 edges
9. `SEInvalidSpecPageRequestException` - 6 edges
10. `SpecTemplateKind` - 5 edges

## Surprising Connections (you probably didn't know these)
- `SpecKind` --uses--> `SpecOwnerKind`  [INFERRED]
  kind/kind.py → kind/enums.py

## Import Cycles
- None detected.

## Communities (20 total, 16 thin omitted)

### Community 2 - "SEInvalidSpecKindException"
Cohesion: 0.14
Nodes (9): SEInvalidSpecKindException, SESpecKindInvalidCode, SESpecKindInvalidDigits, SESpecKindInvalidFolder, SESpecKindInvalidIcon, SESpecKindInvalidOwner, SESpecKindInvalidPrefix, SESpecKindInvalidSection (+1 more)

### Community 4 - "SEInvalidSpecTemplateException"
Cohesion: 0.17
Nodes (7): SEInvalidSpecTemplateException, SESpecTemplateInvalidFile, SESpecTemplateInvalidId, SESpecTemplateInvalidKind, SESpecTemplateInvalidRequiredSections, SESpecTemplateInvalidTarget, SESpecTemplateInvalidVersion

### Community 7 - "SEInvalidSpecIdException"
Cohesion: 0.23
Nodes (5): SEInvalidSpecIdException, SESpecIdInvalidDigits, SESpecIdInvalidNumber, SESpecIdInvalidOwner, SESpecIdInvalidPrefix

### Community 9 - "SEInvalidSpecPageRequestException"
Cohesion: 0.24
Nodes (4): SEInvalidSpecPageRequestException, SESpecPageRequestInvalidKind, SESpecPageRequestInvalidOwner, SESpecPageRequestInvalidTitle

## Knowledge Gaps
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SpecKind` connect `SpecKind` to `SpecOwnerKind`, `.validate_owner_folder`, `kind.py`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Should `SpecKind` be split into smaller, more focused modules?**
  _Cohesion score 0.1452991452991453 - nodes in this community are weakly interconnected._
- **Why does `SpecTemplate` connect `SpecTemplate` to `kind.py`?**
  _High betweenness centrality (0.121) - this node is a cross-community bridge._
- **Should `SEInvalidSpecKindException` be split into smaller, more focused modules?**
  _Cohesion score 0.14210526315789473 - nodes in this community are weakly interconnected._
- **Why does `SpecId` connect `SpecId` to `kind.py`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._