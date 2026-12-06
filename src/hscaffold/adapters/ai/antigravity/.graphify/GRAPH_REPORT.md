# Graph Report - antigravity

## Corpus Check
- 10 files · ~1,638 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 55 nodes · 54 edges · 10 communities (1 shown, 9 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AntigravityAdapter
- AntigravityRuleCheck
- templates
- AntigravityOutputReader

## God Nodes (most connected - your core abstractions)
1. `templates` - 8 edges
2. `AntigravityAdapter` - 7 edges
3. `AntigravityRuleCheck` - 5 edges
4. `AntigravityOutputReader` - 4 edges
5. `The adapter of Antigravity CLI, which says what to write and where, and writes…` - 1 edges
6. `Create the adapter. Args: executable (Optional[str]): The executable to run,…` - 1 edges
7. `Give the path of one file below the root of its scope. Args: kind (FileKind):…` - 1 edges
8. `Build the command of one headless run, with no tool option. Args: executable…` - 1 edges
9. `Read the JSON envelope that ``agy -p --output-format json`` prints into an…` - 1 edges
10. `Name the rule files of ``.agents/rules/`` whose front matter Antigravity CLI…` - 1 edges

## Surprising Connections (you probably didn't know these)
- `AntigravityAdapter` --uses--> `AntigravityOutputReader`  [INFERRED]
  antigravity.py → outputs/output.py

## Import Cycles
- None detected.

## Communities (10 total, 9 thin omitted)

### Community 3 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AntigravityAdapter` connect `AntigravityAdapter` to `antigravity.py`, `AntigravityOutputReader`, `._headless_command`?**
  _High betweenness centrality (0.328) - this node is a cross-community bridge._
- **Why does `AntigravityRuleCheck` connect `AntigravityRuleCheck` to `rule.py`?**
  _High betweenness centrality (0.224) - this node is a cross-community bridge._
- **Why does `AntigravityOutputReader` connect `AntigravityOutputReader` to `AntigravityAdapter`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._