# Graph Report - python

## Corpus Check
- 7 files · ~2,456 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 113 nodes · 125 edges · 13 communities (3 shown, 10 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PythonPack
- checks
- PythonRuleCatalog
- topics
- rules

## God Nodes (most connected - your core abstractions)
1. `PythonPack` - 21 edges
2. `PythonRuleCatalog` - 7 edges
3. `checks` - 6 edges
4. `formatters` - 5 edges
5. `rules` - 4 edges
6. `topics` - 3 edges
7. `options` - 3 edges
8. `TT-01.2` - 2 edges
9. `TT-28.1` - 2 edges
10. `pack` - 1 edges

## Surprising Connections (you probably didn't know these)
- `PythonPack` --uses--> `PythonRuleCatalog`  [INFERRED]
  python.py → rule/catalog.py

## Import Cycles
- None detected.

## Communities (13 total, 10 thin omitted)

### Community 2 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 6 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 7 - "rules"
Cohesion: 0.40
Nodes (4): rules, family, name, statement

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PythonPack` connect `PythonPack` to `python.py`, `PythonRuleCatalog`, `._unknown_toolchain`, `.read_settings`, `.scan`, `.describe`, `.__init__`?**
  _High betweenness centrality (0.472) - this node is a cross-community bridge._
- **Should `python.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10276679841897234 - nodes in this community are weakly interconnected._
- **Why does `PythonRuleCatalog` connect `PythonRuleCatalog` to `python.py`, `PythonPack`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Should `PythonPack` be split into smaller, more focused modules?**
  _Cohesion score 0.12380952380952381 - nodes in this community are weakly interconnected._