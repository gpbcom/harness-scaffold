# Graph Report - credit

## Corpus Check
- 26 files · ~3,360 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 185 nodes · 229 edges · 25 communities (6 shown, 19 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CreditWait
- CreditBudget
- CreditGrant
- SEInvalidCreditGrantException
- CreditHold
- SEInvalidCreditWaitException
- SEInvalidCreditHoldException
- hscaffold_core_exception
- CreditShare
- SEInvalidCreditPolicyException
- SEInvalidCreditShareException

## God Nodes (most connected - your core abstractions)
1. `CreditWait` - 10 edges
2. `CreditGrant` - 9 edges
3. `CreditBudget` - 8 edges
4. `SEInvalidCreditGrantException` - 8 edges
5. `SEInvalidCreditWaitException` - 8 edges
6. `CreditHold` - 7 edges
7. `CreditPolicy` - 7 edges
8. `CreditShare` - 7 edges
9. `SEInvalidCreditHoldException` - 6 edges
10. `CreditWaitReason` - 6 edges

## Surprising Connections (you probably didn't know these)
- `CreditGrant` --uses--> `CreditShare`  [INFERRED]
  grant/grant.py → share/share.py
- `CreditPolicy` --uses--> `CreditBudget`  [INFERRED]
  policy/policy.py → budget/budget.py
- `CreditWait` --uses--> `CreditWaitReason`  [INFERRED]
  wait/wait.py → wait/enums.py

## Import Cycles
- None detected.

## Communities (25 total, 19 thin omitted)

### Community 4 - "SEInvalidCreditGrantException"
Cohesion: 0.20
Nodes (6): SECreditGrantInvalidProvider, SECreditGrantInvalidShare, SECreditGrantInvalidShareId, SECreditGrantInvalidTakenAt, SECreditGrantInvalidTask, SEInvalidCreditGrantException

### Community 6 - "SEInvalidCreditWaitException"
Cohesion: 0.20
Nodes (6): SECreditWaitInvalidProvider, SECreditWaitInvalidReason, SECreditWaitInvalidTask, SECreditWaitInvalidUntil, SECreditWaitRateLimitedWithoutUntil, SEInvalidCreditWaitException

### Community 7 - "SEInvalidCreditHoldException"
Cohesion: 0.27
Nodes (4): SECreditHoldInvalidBackoffStep, SECreditHoldInvalidReportedAt, SECreditHoldInvalidUntil, SEInvalidCreditHoldException

### Community 8 - "hscaffold_core_exception"
Cohesion: 0.28
Nodes (3): SECreditBudgetInvalidRequestsPerMinute, SECreditBudgetInvalidTokensPerMinute, SEInvalidCreditBudgetException

### Community 10 - "SEInvalidCreditPolicyException"
Cohesion: 0.32
Nodes (3): SECreditPolicyInvalidBackoffStep, SECreditPolicyInvalidBudgets, SEInvalidCreditPolicyException

### Community 11 - "SEInvalidCreditShareException"
Cohesion: 0.32
Nodes (3): SECreditShareInvalidRequestsPerMinute, SECreditShareInvalidTokensPerMinute, SEInvalidCreditShareException

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CreditWait` connect `CreditWait` to `grant.py`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Should `CreditWait` be split into smaller, more focused modules?**
  _Cohesion score 0.10333333333333333 - nodes in this community are weakly interconnected._
- **Why does `CreditGrant` connect `CreditGrant` to `CreditShare`, `grant.py`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Should `CreditBudget` be split into smaller, more focused modules?**
  _Cohesion score 0.12105263157894737 - nodes in this community are weakly interconnected._
- **Why does `CreditBudget` connect `CreditBudget` to `grant.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Should `grant.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14619883040935672 - nodes in this community are weakly interconnected._