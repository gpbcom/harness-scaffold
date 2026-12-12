# Graph Report - progress

## Corpus Check
- 18 files · ~3,116 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 176 nodes · 240 edges · 18 communities (4 shown, 14 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ProgressAgentLine
- SEInvalidRunSnapshotException
- RunSnapshot
- SEInvalidProgressAgentLineException
- MachineReading
- ProgressReport
- SEInvalidMachineReadingException
- SEInvalidProgressReportException

## God Nodes (most connected - your core abstractions)
1. `RunSnapshot` - 15 edges
2. `ProgressAgentLine` - 13 edges
3. `SEInvalidRunSnapshotException` - 13 edges
4. `ProgressReport` - 11 edges
5. `SEInvalidProgressAgentLineException` - 10 edges
6. `MachineReading` - 10 edges
7. `AgentLineState` - 7 edges
8. `SEInvalidMachineReadingException` - 7 edges
9. `SEInvalidProgressReportException` - 7 edges
10. `SEProgressAgentLineInvalidAgent` - 3 edges

## Surprising Connections (you probably didn't know these)
- `RunSnapshot` --uses--> `ProgressAgentLine`  [INFERRED]
  run_snapshots/run_snapshot.py → agent_lines/agent_line.py
- `ProgressReport` --uses--> `AgentLineState`  [INFERRED]
  reports/report.py → agent_lines/enums.py
- `ProgressReport` --uses--> `MachineReading`  [INFERRED]
  reports/report.py → machine_readings/machine_reading.py
- `ProgressReport` --uses--> `RunSnapshot`  [INFERRED]
  reports/report.py → run_snapshots/run_snapshot.py
- `ProgressAgentLine` --uses--> `AgentLineState`  [INFERRED]
  agent_lines/agent_line.py → agent_lines/enums.py

## Import Cycles
- None detected.

## Communities (18 total, 14 thin omitted)

### Community 1 - "SEInvalidRunSnapshotException"
Cohesion: 0.12
Nodes (11): SEInvalidRunSnapshotException, SERunSnapshotIntegratedAboveTasks, SERunSnapshotInvalidAgents, SERunSnapshotInvalidElapsed, SERunSnapshotInvalidIntegrated, SERunSnapshotInvalidTasks, SERunSnapshotInvalidTicketId, SERunSnapshotInvalidTitle (+3 more)

### Community 3 - "SEInvalidProgressAgentLineException"
Cohesion: 0.16
Nodes (8): SEInvalidProgressAgentLineException, SEProgressAgentLineInvalidAgent, SEProgressAgentLineInvalidDoing, SEProgressAgentLineInvalidResult, SEProgressAgentLineInvalidState, SEProgressAgentLineInvalidTaskId, SEProgressAgentLineInvalidTier, SEProgressAgentLineInvalidTokens

### Community 7 - "SEInvalidMachineReadingException"
Cohesion: 0.23
Nodes (5): SEInvalidMachineReadingException, SEMachineReadingInvalidCpuPercent, SEMachineReadingInvalidMemoryTotalBytes, SEMachineReadingInvalidMemoryUsedBytes, SEMachineReadingMemoryUsedAboveTotal

### Community 8 - "SEInvalidProgressReportException"
Cohesion: 0.23
Nodes (5): SEInvalidProgressReportException, SEProgressReportInvalidLimits, SEProgressReportInvalidMachine, SEProgressReportInvalidNumber, SEProgressReportInvalidSnapshot

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RunSnapshot` connect `RunSnapshot` to `ProgressAgentLine`, `report.py`, `ProgressReport`?**
  _High betweenness centrality (0.325) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `RunSnapshot` (e.g. with `ProgressReport` and `ProgressAgentLine`) actually correct?**
  _`RunSnapshot` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `ProgressAgentLine` be split into smaller, more focused modules?**
  _Cohesion score 0.12333333333333334 - nodes in this community are weakly interconnected._
- **Why does `ProgressReport` connect `ProgressReport` to `ProgressAgentLine`, `RunSnapshot`, `report.py`, `MachineReading`?**
  _High betweenness centrality (0.307) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `ProgressAgentLine` (e.g. with `AgentLineState` and `RunSnapshot`) actually correct?**
  _`ProgressAgentLine` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidRunSnapshotException` be split into smaller, more focused modules?**
  _Cohesion score 0.11956521739130435 - nodes in this community are weakly interconnected._
- **Why does `ProgressAgentLine` connect `ProgressAgentLine` to `RunSnapshot`, `report.py`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._