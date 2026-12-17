# Graph Report - ticket

## Corpus Check
- 35 files · ~13,088 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 452 nodes · 704 edges · 32 communities (2 shown, 30 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 19 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ticket_errors.py
- TicketAgent
- PlannerFacts
- TicketPlanFile
- SpecItemIndex
- TicketOpening
- Roadmap
- TicketProgressFile
- TicketPlanning
- PlanPage
- PlanApprovalGate
- PlanArrangement
- TicketFlow
- PlanScreen

## God Nodes (most connected - your core abstractions)
1. `TicketPlanFile` - 22 edges
2. `SETicketError` - 20 edges
3. `TicketOpening` - 19 edges
4. `TicketPlanning` - 18 edges
5. `Roadmap` - 15 edges
6. `SpecItemIndex` - 13 edges
7. `TicketProgressFile` - 13 edges
8. `PlanPage` - 13 edges
9. `PlannerFacts` - 11 edges
10. `TicketFlow` - 10 edges

## Surprising Connections (you probably didn't know these)
- `TicketPlanning` --uses--> `TicketAgent`  [INFERRED]
  plan/planning.py → opening/agent/agent.py
- `TicketPlanning` --uses--> `TicketCheck`  [INFERRED]
  plan/planning.py → opening/check/check.py
- `TicketPlanning` --uses--> `TicketOpening`  [INFERRED]
  plan/planning.py → opening/opening.py
- `TicketPlanning` --uses--> `Roadmap`  [INFERRED]
  plan/planning.py → opening/roadmap/roadmap.py
- `TicketOpening` --inherits--> `TicketFlow`  [EXTRACTED]
  opening/opening.py → flow.py

## Import Cycles
- None detected.

## Communities (32 total, 30 thin omitted)

### Community 1 - "ticket_errors.py"
Cohesion: 0.07
Nodes (18): SETicketAgentAnswerInvalid, SETicketCheckFailed, SETicketConfigRefused, SETicketError, SETicketIdInvalid, SETicketItemUnknown, SETicketModuleOff, SETicketPlaceholderMissing (+10 more)

### Community 2 - "TicketAgent"
Cohesion: 0.06
Nodes (3): TicketAgent, PlaceholderFile, TicketTemplate

## Knowledge Gaps
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TicketPlanning` connect `TicketPlanning` to `planning.py`, `TicketAgent`, `PlannerFacts`, `SpecItemIndex`, `TicketOpening`, `Roadmap`, `PlanArrangement`, `TicketFlow`, `PlanScreen`?**
  _High betweenness centrality (0.298) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `TicketPlanFile` (e.g. with `PlanArrangement` and `PlanPage`) actually correct?**
  _`TicketPlanFile` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `planning.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06990622335890878 - nodes in this community are weakly interconnected._
- **Why does `TicketOpening` connect `TicketOpening` to `planning.py`, `TicketAgent`, `SpecItemIndex`, `Roadmap`, `TicketPlanning`, `TicketFlow`?**
  _High betweenness centrality (0.198) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `TicketOpening` (e.g. with `TicketAgent` and `TicketCheck`) actually correct?**
  _`TicketOpening` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `ticket_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07422402159244265 - nodes in this community are weakly interconnected._
- **Why does `TicketPlanFile` connect `TicketPlanFile` to `planning.py`, `TicketPlanning`, `PlanPage`, `PlanApprovalGate`, `PlanArrangement`, `PlanScreen`?**
  _High betweenness centrality (0.185) - this node is a cross-community bridge._