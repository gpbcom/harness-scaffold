# Graph Report - spec

## Corpus Check
- 25 files · ~4,384 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 216 nodes · 303 edges · 24 communities (5 shown, 19 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SpecKind
- SpecTemplate
- SEInvalidSpecKindException
- SpecId
- SpecFinding
- SEInvalidSpecTemplateException
- SpecPageRequest
- SpecOwnerKind
- SEInvalidSpecFindingException
- SEInvalidSpecIdException
- SEInvalidSpecPageRequestException

## God Nodes (most connected - your core abstractions)
1. `SpecKind` - 15 edges
2. `SEInvalidSpecKindException` - 11 edges
3. `SpecTemplate` - 11 edges
4. `SpecId` - 10 edges
5. `SEInvalidSpecTemplateException` - 9 edges
6. `SpecFinding` - 8 edges
7. `SEInvalidSpecFindingException` - 7 edges
8. `SEInvalidSpecIdException` - 7 edges
9. `SpecPageRequest` - 7 edges
10. `SpecCheckName` - 6 edges

## Surprising Connections (you probably didn't know these)
- `SpecFinding` --uses--> `SpecCheckName`  [INFERRED]
  check/finding/finding.py → check/enums.py

## Import Cycles
- None detected.

## Communities (24 total, 19 thin omitted)

### Community 2 - "SEInvalidSpecKindException"
Cohesion: 0.14
Nodes (9): SEInvalidSpecKindException, SESpecKindInvalidCode, SESpecKindInvalidDigits, SESpecKindInvalidFolder, SESpecKindInvalidIcon, SESpecKindInvalidOwner, SESpecKindInvalidPrefix, SESpecKindInvalidSection (+1 more)

### Community 6 - "SEInvalidSpecTemplateException"
Cohesion: 0.17
Nodes (7): SEInvalidSpecTemplateException, SESpecTemplateInvalidFile, SESpecTemplateInvalidId, SESpecTemplateInvalidKind, SESpecTemplateInvalidRequiredSections, SESpecTemplateInvalidTarget, SESpecTemplateInvalidVersion

### Community 9 - "SEInvalidSpecFindingException"
Cohesion: 0.23
Nodes (5): SEInvalidSpecFindingException, SESpecFindingInvalidCheck, SESpecFindingInvalidLine, SESpecFindingInvalidMessage, SESpecFindingInvalidPage

### Community 10 - "SEInvalidSpecIdException"
Cohesion: 0.23
Nodes (5): SEInvalidSpecIdException, SESpecIdInvalidDigits, SESpecIdInvalidNumber, SESpecIdInvalidOwner, SESpecIdInvalidPrefix

### Community 11 - "SEInvalidSpecPageRequestException"
Cohesion: 0.24
Nodes (4): SEInvalidSpecPageRequestException, SESpecPageRequestInvalidKind, SESpecPageRequestInvalidOwner, SESpecPageRequestInvalidTitle

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SpecKind` connect `SpecKind` to `finding.py`?**
  _High betweenness centrality (0.136) - this node is a cross-community bridge._
- **Should `SpecKind` be split into smaller, more focused modules?**
  _Cohesion score 0.12413793103448276 - nodes in this community are weakly interconnected._
- **Why does `SpecTemplate` connect `SpecTemplate` to `finding.py`?**
  _High betweenness centrality (0.102) - this node is a cross-community bridge._
- **Should `SEInvalidSpecKindException` be split into smaller, more focused modules?**
  _Cohesion score 0.14210526315789473 - nodes in this community are weakly interconnected._
- **Why does `SpecId` connect `SpecId` to `finding.py`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._