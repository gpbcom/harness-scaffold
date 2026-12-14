# Graph Report - python

## Corpus Check
- 6 files · ~2,346 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 99 nodes · 112 edges · 10 communities (2 shown, 8 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PythonPack
- PythonRuleCatalog
- topics
- rules

## God Nodes (most connected - your core abstractions)
1. `PythonPack` - 21 edges
2. `PythonRuleCatalog` - 7 edges
3. `rules` - 4 edges
4. `topics` - 3 edges
5. `options` - 3 edges
6. `TT-01.2` - 2 edges
7. `TT-28.1` - 2 edges
8. `topic` - 1 edges
9. `label` - 1 edges
10. `label` - 1 edges

## Surprising Connections (you probably didn't know these)
- `PythonPack` --uses--> `PythonRuleCatalog`  [INFERRED]
  python.py → rule/catalog.py

## Import Cycles
- None detected.

## Communities (10 total, 8 thin omitted)

### Community 6 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 7 - "rules"
Cohesion: 0.40
Nodes (4): rules, family, name, statement

## Knowledge Gaps
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PythonPack` connect `PythonPack` to `python.py`, `PythonRuleCatalog`, `.toolchain_skeleton`, `._unknown_toolchain`, `.read_settings`?**
  _High betweenness centrality (0.604) - this node is a cross-community bridge._
- **Should `python.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10822510822510822 - nodes in this community are weakly interconnected._
- **Why does `PythonRuleCatalog` connect `PythonRuleCatalog` to `python.py`, `PythonPack`?**
  _High betweenness centrality (0.210) - this node is a cross-community bridge._
- **Should `PythonPack` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._