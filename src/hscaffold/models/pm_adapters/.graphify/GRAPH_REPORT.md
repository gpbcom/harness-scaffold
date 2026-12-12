# Graph Report - pm_adapters

## Corpus Check
- 41 files · ~5,730 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 346 nodes · 498 edges · 39 communities (10 shown, 29 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 8 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- BoardItem
- SEInvalidBoardItemException
- ToolAccount
- hscaffold_exceptions
- SEProjectToolError
- TicketState
- ColumnMapping
- SEInvalidColumnMappingException
- SEInvalidItemLinkException
- ItemLink
- PmModel
- Degradation
- SEInvalidDegradationException
- SEInvalidFiledIssueException
- FiledIssue
- ToolDescription
- SEInvalidProjectBoardException
- SEInvalidToolAccountException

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
  board_items/board_item.py → enums.py
- `BoardItem` --uses--> `TicketState`  [INFERRED]
  board_items/board_item.py → enums.py
- `BoardItem` --uses--> `ToolAccount`  [INFERRED]
  board_items/board_item.py → tool_accounts/tool_account.py
- `ColumnMapping` --uses--> `TicketState`  [INFERRED]
  column_mappings/column_mapping.py → enums.py
- `ToolDescription` --uses--> `PmCapability`  [INFERRED]
  descriptions/description.py → enums.py

## Import Cycles
- None detected.

## Communities (39 total, 29 thin omitted)

### Community 1 - "SEInvalidBoardItemException"
Cohesion: 0.10
Nodes (14): SEBoardItemInvalidAssignee, SEBoardItemInvalidBlockedBy, SEBoardItemInvalidClosed, SEBoardItemInvalidColumn, SEBoardItemInvalidKind, SEBoardItemInvalidLabels, SEBoardItemInvalidMilestone, SEBoardItemInvalidParent (+6 more)

### Community 4 - "hscaffold_exceptions"
Cohesion: 0.12
Nodes (8): SEAccessCheckInvalidAccount, SEAccessCheckInvalidGranted, SEAccessCheckInvalidNeeded, SEInvalidAccessCheckException, SEInvalidToolDescriptionException, SEToolDescriptionInvalidCapabilities, SEToolDescriptionInvalidInterfaceVersion, SEToolDescriptionInvalidToolId

### Community 5 - "SEProjectToolError"
Cohesion: 0.14
Nodes (8): SEProjectToolClaimedError, SEProjectToolColumnError, SEProjectToolError, SEProjectToolRateLimitedError, SEProjectToolRefusedError, SEProjectToolTransitionError, SEProjectToolUnauthorizedError, SEProjectToolUnreachableError

### Community 6 - "TicketState"
Cohesion: 0.17
Nodes (5): BoardItemKind, FiledIssueKind, LinkKind, PmCapability, TicketState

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

### Community 17 - "SEInvalidProjectBoardException"
Cohesion: 0.27
Nodes (4): SEInvalidProjectBoardException, SEProjectBoardInvalidName, SEProjectBoardInvalidToolId, SEProjectBoardInvalidUrl

### Community 18 - "SEInvalidToolAccountException"
Cohesion: 0.27
Nodes (4): SEInvalidToolAccountException, SEToolAccountInvalidDisplayName, SEToolAccountInvalidHandle, SEToolAccountInvalidId

## Knowledge Gaps
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PmModel` connect `PmModel` to `BoardItem`, `pydantic`, `ToolAccount`, `ColumnMapping`, `ItemLink`, `Degradation`, `FiledIssue`, `ToolDescription`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `BoardItem` (e.g. with `BoardItemKind` and `TicketState`) actually correct?**
  _`BoardItem` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `BoardItem` be split into smaller, more focused modules?**
  _Cohesion score 0.12183908045977011 - nodes in this community are weakly interconnected._
- **Why does `BoardItem` connect `BoardItem` to `ToolAccount`, `pydantic`, `PmModel`, `TicketState`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Should `SEInvalidBoardItemException` be split into smaller, more focused modules?**
  _Cohesion score 0.09655172413793103 - nodes in this community are weakly interconnected._
- **Why does `ColumnMapping` connect `ColumnMapping` to `pydantic`, `PmModel`, `TicketState`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `ToolAccount` be split into smaller, more focused modules?**
  _Cohesion score 0.12987012987012986 - nodes in this community are weakly interconnected._