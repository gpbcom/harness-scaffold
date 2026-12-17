# Graph Report - ticket

## Corpus Check
- 33 files · ~12,752 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 442 nodes · 695 edges · 32 communities (1 shown, 31 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 25 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ticket_errors.py
- TicketPlanFile
- PlannerFacts
- SpecItemIndex
- TicketOpening
- Roadmap
- TicketProgressFile
- TicketPlanning
- PlanPage
- PlanApprovalGate
- PlanArrangement
- TicketFlow
- TicketAgent
- TicketTemplate
- PlanScreen

## God Nodes (most connected - your core abstractions)
1. `TicketPlanFile` - 27 edges
2. `SETicketError` - 20 edges
3. `TicketOpening` - 20 edges
4. `TicketPlanning` - 20 edges
5. `TicketProgressFile` - 16 edges
6. `Roadmap` - 15 edges
7. `SpecItemIndex` - 13 edges
8. `PlanPage` - 13 edges
9. `PlannerFacts` - 12 edges
10. `PlanApprovalGate` - 11 edges

## Surprising Connections (you probably didn't know these)
- `TicketOpening` --uses--> `TicketAgent`  [INFERRED]
  opening/opening.py → agent/agent.py
- `TicketPlanning` --uses--> `TicketAgent`  [INFERRED]
  plan/planning.py → agent/agent.py
- `TicketPlanning` --uses--> `TicketCheck`  [INFERRED]
  plan/planning.py → opening/check/check.py
- `TicketOpening` --uses--> `TicketProgressFile`  [INFERRED]
  opening/opening.py → progress/progress.py
- `TicketPlanning` --uses--> `TicketOpening`  [INFERRED]
  plan/planning.py → opening/opening.py

## Import Cycles
- None detected.

## Communities (32 total, 31 thin omitted)

### Community 1 - "ticket_errors.py"
Cohesion: 0.07
Nodes (18): SETicketAgentAnswerInvalid, SETicketCheckFailed, SETicketConfigRefused, SETicketError, SETicketIdInvalid, SETicketItemUnknown, SETicketModuleOff, SETicketPlaceholderMissing (+10 more)

## Knowledge Gaps
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TicketPlanning` connect `TicketPlanning` to `planning.py`, `TicketPlanFile`, `PlannerFacts`, `SpecItemIndex`, `TicketOpening`, `Roadmap`, `TicketProgressFile`, `PlanArrangement`, `TicketFlow`, `TicketAgent`, `PlanScreen`?**
  _High betweenness centrality (0.338) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `TicketPlanFile` (e.g. with `PlanApprovalGate` and `PlanArrangement`) actually correct?**
  _`TicketPlanFile` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `planning.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06935908691834942 - nodes in this community are weakly interconnected._
- **Why does `TicketPlanFile` connect `TicketPlanFile` to `planning.py`, `PlannerFacts`, `TicketPlanning`, `PlanPage`, `PlanApprovalGate`, `PlanArrangement`, `PlanScreen`?**
  _High betweenness centrality (0.241) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `TicketOpening` (e.g. with `TicketAgent` and `TicketCheck`) actually correct?**
  _`TicketOpening` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `ticket_errors.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07422402159244265 - nodes in this community are weakly interconnected._
- **Why does `TicketOpening` connect `TicketOpening` to `planning.py`, `SpecItemIndex`, `Roadmap`, `TicketProgressFile`, `TicketPlanning`, `TicketFlow`, `TicketAgent`, `TicketTemplate`?**
  _High betweenness centrality (0.232) - this node is a cross-community bridge._