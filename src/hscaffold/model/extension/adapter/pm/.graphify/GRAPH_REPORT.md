# Graph Report - pm

## Corpus Check
- 48 files · ~5,710 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 353 nodes · 498 edges · 45 communities (10 shown, 35 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SEInvalidBoardItemException
- BoardItem
- TicketState
- ToolAccount
- hscaffold_core_exception
- ColumnMapping
- SEProjectToolError
- SEInvalidColumnMappingException
- SEInvalidItemLinkException
- ItemLink
- PmModel
- Degradation
- SEInvalidDegradationException
- SEInvalidFiledIssueException
- FiledIssue
- SEInvalidToolDescriptionException
- SEInvalidProjectBoardException

## God Nodes (most connected - your core abstractions)
1. `BoardItem` - 19 edges
2. `SEInvalidBoardItemException` - 16 edges
3. `ColumnMapping` - 12 edges
4. `PmModel` - 12 edges
5. `SEProjectToolError` - 11 edges
6. `ToolAccount` - 10 edges
7. `SEInvalidColumnMappingException` - 9 edges
8. `TicketState` - 9 edges
9. `ItemLink` - 9 edges
10. `AccessCheck` - 8 edges

## Surprising Connections (you probably didn't know these)
- `BoardItem` --uses--> `BoardItemKind`  [INFERRED]
  board/item/item.py → enums.py
- `BoardItem` --uses--> `TicketState`  [INFERRED]
  board/item/item.py → enums.py
- `BoardItem` --uses--> `ToolAccount`  [INFERRED]
  board/item/item.py → tool/account/account.py
- `ColumnMapping` --uses--> `TicketState`  [INFERRED]
  column/mapping/mapping.py → enums.py
- `FiledIssue` --uses--> `FiledIssueKind`  [INFERRED]
  filed/issue/issue.py → enums.py

## Import Cycles
- None detected.

## Communities (45 total, 35 thin omitted)

### Community 0 - "SEInvalidBoardItemException"
Cohesion: 0.10
Nodes (14): SEBoardItemInvalidAssignee, SEBoardItemInvalidBlockedBy, SEBoardItemInvalidClosed, SEBoardItemInvalidColumn, SEBoardItemInvalidKind, SEBoardItemInvalidLabels, SEBoardItemInvalidMilestone, SEBoardItemInvalidParent (+6 more)

### Community 3 - "TicketState"
Cohesion: 0.13
Nodes (6): ToolDescription, BoardItemKind, FiledIssueKind, LinkKind, PmCapability, TicketState

### Community 5 - "hscaffold_core_exception"
Cohesion: 0.12
Nodes (8): SEAccessCheckInvalidAccount, SEAccessCheckInvalidGranted, SEAccessCheckInvalidNeeded, SEInvalidAccessCheckException, SEInvalidToolAccountException, SEToolAccountInvalidDisplayName, SEToolAccountInvalidHandle, SEToolAccountInvalidId

### Community 7 - "SEProjectToolError"
Cohesion: 0.14
Nodes (8): SEProjectToolClaimedError, SEProjectToolColumnError, SEProjectToolError, SEProjectToolRateLimitedError, SEProjectToolRefusedError, SEProjectToolTransitionError, SEProjectToolUnauthorizedError, SEProjectToolUnreachableError

### Community 8 - "SEInvalidColumnMappingException"
Cohesion: 0.17
Nodes (7): SEColumnMappingInvalidBacklog, SEColumnMappingInvalidDone, SEColumnMappingInvalidInReview, SEColumnMappingInvalidPlanned, SEColumnMappingInvalidReady, SEColumnMappingInvalidRunning, SEInvalidColumnMappingException

### Community 9 - "SEInvalidItemLinkException"
Cohesion: 0.20
Nodes (6): SEInvalidItemLinkException, SEItemLinkInvalidExact, SEItemLinkInvalidFromId, SEItemLinkInvalidKind, SEItemLinkInvalidToId, SEItemLinkInvalidToolLink

### Community 13 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidAdapter, SEDegradationInvalidInstead, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 14 - "SEInvalidFiledIssueException"
Cohesion: 0.23
Nodes (5): SEFiledIssueInvalidFingerprint, SEFiledIssueInvalidKind, SEFiledIssueInvalidToolId, SEFiledIssueInvalidUrl, SEInvalidFiledIssueException

### Community 16 - "SEInvalidToolDescriptionException"
Cohesion: 0.27
Nodes (4): SEInvalidToolDescriptionException, SEToolDescriptionInvalidCapabilities, SEToolDescriptionInvalidInterfaceVersion, SEToolDescriptionInvalidToolId

### Community 17 - "SEInvalidProjectBoardException"
Cohesion: 0.27
Nodes (4): SEInvalidProjectBoardException, SEProjectBoardInvalidName, SEProjectBoardInvalidToolId, SEProjectBoardInvalidUrl

## Knowledge Gaps
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PmModel` connect `PmModel` to `BoardItem`, `pydantic`, `TicketState`, `ToolAccount`, `ColumnMapping`, `ItemLink`, `Degradation`, `FiledIssue`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `BoardItem` (e.g. with `BoardItemKind` and `TicketState`) actually correct?**
  _`BoardItem` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidBoardItemException` be split into smaller, more focused modules?**
  _Cohesion score 0.09655172413793103 - nodes in this community are weakly interconnected._
- **Why does `BoardItem` connect `BoardItem` to `PmModel`, `pydantic`, `TicketState`, `ToolAccount`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Should `BoardItem` be split into smaller, more focused modules?**
  _Cohesion score 0.12183908045977011 - nodes in this community are weakly interconnected._
- **Why does `ColumnMapping` connect `ColumnMapping` to `PmModel`, `pydantic`, `TicketState`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Should `TicketState` be split into smaller, more focused modules?**
  _Cohesion score 0.13043478260869565 - nodes in this community are weakly interconnected._