# Graph Report - ticket

## Corpus Check
- 24 files · ~12,044 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 393 nodes · 633 edges · 25 communities (1 shown, 24 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TicketPlanFile
- ticket_errors.py
- TicketOpening
- Roadmap
- TicketProgressFile
- PlannerFacts
- TicketCheck
- TicketPlanning
- PlanApprovalGate
- PlanArrangement
- TicketFlow
- TicketAgent

## God Nodes (most connected - your core abstractions)
1. `TicketPlanFile` - 33 edges
2. `TicketOpening` - 20 edges
3. `SETicketError` - 19 edges
4. `TicketPlanning` - 18 edges
5. `TicketProgressFile` - 16 edges
6. `TicketCheck` - 15 edges
7. `Roadmap` - 15 edges
8. `PlannerFacts` - 14 edges
9. `PlanApprovalGate` - 11 edges
10. `TicketFlow` - 10 edges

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

## Communities (25 total, 24 thin omitted)

### Community 2 - "ticket_errors.py"
Cohesion: 0.08
Nodes (17): SETicketAgentAnswerInvalid, SETicketCheckFailed, SETicketConfigRefused, SETicketError, SETicketIdInvalid, SETicketItemUnknown, SETicketModuleOff, SETicketPlanApproved (+9 more)

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TicketPlanning` connect `TicketPlanning` to `planning.py`, `TicketPlanFile`, `TicketOpening`, `Roadmap`, `TicketProgressFile`, `PlannerFacts`, `TicketCheck`, `PlanArrangement`, `TicketFlow`, `TicketAgent`?**
  _High betweenness centrality (0.366) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `TicketPlanFile` (e.g. with `PlanApprovalGate` and `PlanArrangement`) actually correct?**
  _`TicketPlanFile` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `planning.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07922077922077922 - nodes in this community are weakly interconnected._
- **Why does `TicketPlanFile` connect `TicketPlanFile` to `planning.py`, `PlannerFacts`, `TicketPlanning`, `PlanApprovalGate`, `PlanArrangement`?**
  _High betweenness centrality (0.285) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `TicketOpening` (e.g. with `TicketAgent` and `TicketCheck`) actually correct?**
  _`TicketOpening` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `TicketPlanFile` be split into smaller, more focused modules?**
  _Cohesion score 0.06676342525399129 - nodes in this community are weakly interconnected._
- **Why does `TicketOpening` connect `TicketOpening` to `planning.py`, `Roadmap`, `TicketProgressFile`, `TicketCheck`, `TicketPlanning`, `TicketFlow`, `TicketAgent`?**
  _High betweenness centrality (0.209) - this node is a cross-community bridge._