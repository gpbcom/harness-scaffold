# Graph Report - ticket

## Corpus Check
- 9 files · ~1,798 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 93 nodes · 128 edges · 25 communities (1 shown, 24 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TicketDraft
- SEInvalidTicketDraftException
- roadmap_ticket_row_exceptions.py
- SEInvalidRoadmapTicketRowException
- RoadmapTicketRow
- SERoadmapTicketRowInvalidEpic
- SERoadmapTicketRowInvalidId
- SERoadmapTicketRowInvalidPhasePage
- SERoadmapTicketRowInvalidPhaseTitle
- SERoadmapTicketRowInvalidPrerequisites
- SERoadmapTicketRowInvalidTitle
- SERoadmapTicketRowInvalidWhere

## God Nodes (most connected - your core abstractions)
1. `SEInvalidRoadmapTicketRowException` - 13 edges
2. `RoadmapTicketRow` - 13 edges
3. `TicketDraft` - 8 edges
4. `SEInvalidTicketDraftException` - 8 edges
5. `SETicketDraftInvalidAssumptions` - 3 edges
6. `SETicketDraftInvalidCriteria` - 3 edges
7. `SETicketDraftInvalidDelivers` - 3 edges
8. `SETicketDraftInvalidOutOfScope` - 3 edges
9. `SETicketDraftInvalidSections` - 3 edges
10. `SERoadmapTicketRowInvalidDelivers` - 3 edges

## Surprising Connections (you probably didn't know these)
- `SERoadmapTicketRowInvalidDelivers` --inherits--> `SEInvalidRoadmapTicketRowException`  [EXTRACTED]
  row/exception/roadmap_ticket_row_exceptions.py → row/exception/roadmap_ticket_row_exceptions.py  _Bridges community 4 → community 3_
- `SERoadmapTicketRowInvalidEpic` --inherits--> `SEInvalidRoadmapTicketRowException`  [EXTRACTED]
  row/exception/roadmap_ticket_row_exceptions.py → row/exception/roadmap_ticket_row_exceptions.py  _Bridges community 4 → community 10_
- `SERoadmapTicketRowInvalidId` --inherits--> `SEInvalidRoadmapTicketRowException`  [EXTRACTED]
  row/exception/roadmap_ticket_row_exceptions.py → row/exception/roadmap_ticket_row_exceptions.py  _Bridges community 4 → community 11_
- `SERoadmapTicketRowInvalidPhasePage` --inherits--> `SEInvalidRoadmapTicketRowException`  [EXTRACTED]
  row/exception/roadmap_ticket_row_exceptions.py → row/exception/roadmap_ticket_row_exceptions.py  _Bridges community 4 → community 12_
- `SERoadmapTicketRowInvalidPhaseTitle` --inherits--> `SEInvalidRoadmapTicketRowException`  [EXTRACTED]
  row/exception/roadmap_ticket_row_exceptions.py → row/exception/roadmap_ticket_row_exceptions.py  _Bridges community 4 → community 13_

## Import Cycles
- None detected.

## Communities (25 total, 24 thin omitted)

### Community 1 - "SEInvalidTicketDraftException"
Cohesion: 0.18
Nodes (6): SEInvalidTicketDraftException, SETicketDraftInvalidAssumptions, SETicketDraftInvalidCriteria, SETicketDraftInvalidDelivers, SETicketDraftInvalidOutOfScope, SETicketDraftInvalidSections

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RoadmapTicketRow` connect `RoadmapTicketRow` to `row.py`, `field_validator`, `JsonValue`, `.validate_phase_page`, `.validate_sprint`, `.validate_epic`, `.validate_where`, `.validate_title`?**
  _High betweenness centrality (0.151) - this node is a cross-community bridge._
- **Why does `TicketDraft` connect `TicketDraft` to `row.py`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Why does `SEInvalidRoadmapTicketRowException` connect `SEInvalidRoadmapTicketRowException` to `roadmap_ticket_row_exceptions.py`, `SERoadmapTicketRowInvalidEpic`, `SERoadmapTicketRowInvalidId`, `SERoadmapTicketRowInvalidPhasePage`, `SERoadmapTicketRowInvalidPhaseTitle`, `SERoadmapTicketRowInvalidPrerequisites`, `SERoadmapTicketRowInvalidTitle`, `SERoadmapTicketRowInvalidWhere`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._