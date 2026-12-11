# Graph Report - orchestrator

## Corpus Check
- 19 files · ~3,418 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 173 nodes · 228 edges · 19 communities (4 shown, 15 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Handoff
- IntegrationResult
- SEInvalidHandoffException
- SEInvalidIntegrationResultException
- GitRefusal
- Worktree
- SEInvalidWorktreeException
- SEInvalidGitRefusalException
- HandoffStatus

## God Nodes (most connected - your core abstractions)
1. `SEInvalidHandoffException` - 11 edges
2. `Handoff` - 11 edges
3. `IntegrationResult` - 11 edges
4. `SEInvalidIntegrationResultException` - 10 edges
5. `SEInvalidWorktreeException` - 8 edges
6. `Worktree` - 8 edges
7. `GitRefusal` - 7 edges
8. `GitAction` - 6 edges
9. `SEInvalidGitRefusalException` - 6 edges
10. `HandoffStatus` - 5 edges

## Surprising Connections (you probably didn't know these)
- `GitRefusal` --uses--> `GitAction`  [INFERRED]
  git_refusals/git_refusal.py → git_refusals/enums.py

## Import Cycles
- None detected.

## Communities (19 total, 15 thin omitted)

### Community 2 - "SEInvalidHandoffException"
Cohesion: 0.14
Nodes (9): SEHandoffBlockedWithoutBlockers, SEHandoffInvalidAssumptions, SEHandoffInvalidBaseTree, SEHandoffInvalidBlockedBy, SEHandoffInvalidFiles, SEHandoffInvalidPatch, SEHandoffInvalidStatus, SEHandoffInvalidTask (+1 more)

### Community 3 - "SEInvalidIntegrationResultException"
Cohesion: 0.16
Nodes (8): SEIntegrationResultConflictWithoutTask, SEIntegrationResultInvalidAppended, SEIntegrationResultInvalidConflictOwners, SEIntegrationResultInvalidConflictTask, SEIntegrationResultInvalidIntegrated, SEIntegrationResultInvalidPending, SEIntegrationResultInvalidRefused, SEInvalidIntegrationResultException

### Community 7 - "SEInvalidWorktreeException"
Cohesion: 0.20
Nodes (6): SEInvalidWorktreeException, SEWorktreeInvalidBaseTree, SEWorktreeInvalidPath, SEWorktreeInvalidStartCommit, SEWorktreeInvalidTask, SEWorktreeInvalidTicket

### Community 8 - "SEInvalidGitRefusalException"
Cohesion: 0.24
Nodes (4): SEGitRefusalInvalidAction, SEGitRefusalInvalidAt, SEGitRefusalInvalidTask, SEInvalidGitRefusalException

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Handoff` connect `Handoff` to `git_refusal.py`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Should `Handoff` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `IntegrationResult` connect `IntegrationResult` to `git_refusal.py`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Should `IntegrationResult` be split into smaller, more focused modules?**
  _Cohesion score 0.1341991341991342 - nodes in this community are weakly interconnected._
- **Why does `Worktree` connect `Worktree` to `git_refusal.py`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Should `SEInvalidHandoffException` be split into smaller, more focused modules?**
  _Cohesion score 0.14210526315789473 - nodes in this community are weakly interconnected._