# Graph Report - ticket

## Corpus Check
- 14 files · ~2,231 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 118 nodes · 156 edges · 15 communities (3 shown, 12 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RoadmapTicketRow
- SEInvalidRoadmapTicketRowException
- TicketDraft
- SEInvalidTicketDraftException
- PlanAnswer
- SEInvalidPlanAnswerException

## God Nodes (most connected - your core abstractions)
1. `SEInvalidRoadmapTicketRowException` - 13 edges
2. `RoadmapTicketRow` - 13 edges
3. `TicketDraft` - 8 edges
4. `SEInvalidTicketDraftException` - 8 edges
5. `PlanAnswer` - 5 edges
6. `SEInvalidPlanAnswerException` - 5 edges
7. `SETicketDraftInvalidAssumptions` - 3 edges
8. `SETicketDraftInvalidCriteria` - 3 edges
9. `SETicketDraftInvalidDelivers` - 3 edges
10. `SETicketDraftInvalidOutOfScope` - 3 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (15 total, 12 thin omitted)

### Community 1 - "SEInvalidRoadmapTicketRowException"
Cohesion: 0.12
Nodes (11): SEInvalidRoadmapTicketRowException, SERoadmapTicketRowInvalidDelivers, SERoadmapTicketRowInvalidDoneWhen, SERoadmapTicketRowInvalidEpic, SERoadmapTicketRowInvalidId, SERoadmapTicketRowInvalidPhasePage, SERoadmapTicketRowInvalidPhaseTitle, SERoadmapTicketRowInvalidPrerequisites (+3 more)

### Community 3 - "SEInvalidTicketDraftException"
Cohesion: 0.20
Nodes (6): SEInvalidTicketDraftException, SETicketDraftInvalidAssumptions, SETicketDraftInvalidCriteria, SETicketDraftInvalidDelivers, SETicketDraftInvalidOutOfScope, SETicketDraftInvalidSections

### Community 6 - "SEInvalidPlanAnswerException"
Cohesion: 0.32
Nodes (3): SEInvalidPlanAnswerException, SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RoadmapTicketRow` connect `RoadmapTicketRow` to `answer.py`?**
  _High betweenness centrality (0.305) - this node is a cross-community bridge._
- **Should `RoadmapTicketRow` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._
- **Why does `TicketDraft` connect `TicketDraft` to `answer.py`?**
  _High betweenness centrality (0.195) - this node is a cross-community bridge._
- **Should `SEInvalidRoadmapTicketRowException` be split into smaller, more focused modules?**
  _Cohesion score 0.11956521739130435 - nodes in this community are weakly interconnected._
- **Why does `PlanAnswer` connect `PlanAnswer` to `answer.py`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._