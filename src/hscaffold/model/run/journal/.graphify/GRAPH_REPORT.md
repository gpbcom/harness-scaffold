# Graph Report - journal

## Corpus Check
- 9 files · ~2,054 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 104 nodes · 139 edges · 10 communities (2 shown, 8 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RunJournal
- SEInvalidJournalTaskException
- JournalTask
- SEInvalidRunJournalException
- JournalTaskState

## God Nodes (most connected - your core abstractions)
1. `RunJournal` - 14 edges
2. `JournalTask` - 14 edges
3. `SEInvalidJournalTaskException` - 12 edges
4. `SEInvalidRunJournalException` - 9 edges
5. `JournalTaskState` - 7 edges
6. `SERunJournalDuplicateTask` - 3 edges
7. `SERunJournalInvalidOwnFiles` - 3 edges
8. `SERunJournalInvalidPlanDigest` - 3 edges
9. `SERunJournalInvalidTasks` - 3 edges
10. `SERunJournalInvalidTicket` - 3 edges

## Surprising Connections (you probably didn't know these)
- `JournalTask` --uses--> `JournalTaskState`  [INFERRED]
  task/task.py → enums.py
- `RunJournal` --uses--> `JournalTask`  [INFERRED]
  journal.py → task/task.py
- `RunJournal` --uses--> `JournalTaskState`  [INFERRED]
  journal.py → enums.py

## Import Cycles
- None detected.

## Communities (10 total, 8 thin omitted)

### Community 1 - "SEInvalidJournalTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidJournalTaskException, SEJournalTaskEndedBeforeStarted, SEJournalTaskInvalidDigest, SEJournalTaskInvalidEnded, SEJournalTaskInvalidHandoff, SEJournalTaskInvalidId, SEJournalTaskInvalidStarted, SEJournalTaskInvalidState (+2 more)

### Community 3 - "SEInvalidRunJournalException"
Cohesion: 0.16
Nodes (7): SEInvalidRunJournalException, SERunJournalDuplicateTask, SERunJournalInvalidOwnFiles, SERunJournalInvalidPlanDigest, SERunJournalInvalidTasks, SERunJournalInvalidTicket, SERunJournalUnknownTask

## Knowledge Gaps
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RunJournal` connect `RunJournal` to `JournalTask`, `journal.py`, `JournalTaskState`?**
  _High betweenness centrality (0.188) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `RunJournal` (e.g. with `JournalTaskState` and `JournalTask`) actually correct?**
  _`RunJournal` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `RunJournal` be split into smaller, more focused modules?**
  _Cohesion score 0.10869565217391304 - nodes in this community are weakly interconnected._
- **Why does `JournalTask` connect `JournalTask` to `RunJournal`, `journal.py`, `JournalTaskState`?**
  _High betweenness centrality (0.167) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `JournalTask` (e.g. with `RunJournal` and `JournalTaskState`) actually correct?**
  _`JournalTask` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidJournalTaskException` be split into smaller, more focused modules?**
  _Cohesion score 0.12987012987012986 - nodes in this community are weakly interconnected._
- **Why does `JournalTaskState` connect `JournalTaskState` to `RunJournal`, `JournalTask`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._