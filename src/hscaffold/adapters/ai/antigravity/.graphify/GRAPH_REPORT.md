# Graph Report - antigravity

## Corpus Check
- 10 files · ~2,729 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 103 nodes · 121 edges · 10 communities (1 shown, 9 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AntigravityAdapter
- AntigravityOutputReader
- AntigravityRuleCheck
- templates

## God Nodes (most connected - your core abstractions)
1. `AntigravityAdapter` - 16 edges
2. `AntigravityOutputReader` - 10 edges
3. `templates` - 8 edges
4. `AntigravityRuleCheck` - 5 edges
5. `The adapter of Antigravity CLI, which says what to write and where, and writes…` - 1 edges
6. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
7. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
8. `List the files of one scope. Args: config (HarnessConfig): The configuration of…` - 1 edges
9. `Build the command of one headless run, with no tool option. Args: executable…` - 1 edges
10. `Declare the project and the global scopes. Returns: List[ScopeSpec]: The…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `AntigravityAdapter` --uses--> `AntigravityOutputReader`  [INFERRED]
  antigravity_adapter.py → outputs/output_reader.py

## Import Cycles
- None detected.

## Communities (10 total, 9 thin omitted)

### Community 5 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AntigravityAdapter` connect `AntigravityAdapter` to `antigravity_adapter.py`, `AntigravityOutputReader`, `._files`, `.ci_lacks`?**
  _High betweenness centrality (0.546) - this node is a cross-community bridge._
- **Should `AntigravityAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.09486166007905138 - nodes in this community are weakly interconnected._
- **Why does `AntigravityOutputReader` connect `AntigravityOutputReader` to `AntigravityAdapter`, `antigravity_adapter.py`?**
  _High betweenness centrality (0.314) - this node is a cross-community bridge._
- **Should `antigravity_adapter.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10276679841897234 - nodes in this community are weakly interconnected._
- **Why does `AntigravityRuleCheck` connect `AntigravityRuleCheck` to `antigravity_adapter.py`?**
  _High betweenness centrality (0.146) - this node is a cross-community bridge._