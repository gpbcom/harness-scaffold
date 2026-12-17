# Graph Report - python

## Corpus Check
- 5 files · ~2,026 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 97 nodes · 104 edges · 10 communities (3 shown, 7 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PythonPack
- checks
- topics
- rules

## God Nodes (most connected - your core abstractions)
1. `PythonPack` - 20 edges
2. `checks` - 6 edges
3. `formatters` - 5 edges
4. `rules` - 4 edges
5. `topics` - 3 edges
6. `options` - 3 edges
7. `TT-01.2` - 2 edges
8. `TT-28.1` - 2 edges
9. `pack` - 1 edges
10. `name` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (10 total, 7 thin omitted)

### Community 2 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 6 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 7 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PythonPack` connect `PythonPack` to `python.py`, `.toolchain_skeleton`, `._unknown_toolchain`, `.read_settings`, `.scan`?**
  _High betweenness centrality (0.440) - this node is a cross-community bridge._
- **Should `python.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._
- **Should `PythonPack` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._