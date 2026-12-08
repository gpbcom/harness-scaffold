# Graph Report - python

## Corpus Check
- 3 files · ~1,216 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 77 nodes · 86 edges · 8 communities (1 shown, 7 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PythonPack
- topics

## God Nodes (most connected - your core abstractions)
1. `PythonPack` - 20 edges
2. `topics` - 3 edges
3. `options` - 3 edges
4. `TT-01.2` - 2 edges
5. `TT-28.1` - 2 edges
6. `topic` - 1 edges
7. `label` - 1 edges
8. `label` - 1 edges
9. `The Python language pack: uv, ruff, mypy and pytest by default, Poetry as a…` - 1 edges
10. `Create the pack. Args: logger (Optional[Logger]): Logger to use, a default one…` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (8 total, 7 thin omitted)

### Community 5 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PythonPack` connect `PythonPack` to `python.py`, `.toolchain_skeleton`, `._unknown_toolchain`, `.read_settings`, `.rules`?**
  _High betweenness centrality (0.670) - this node is a cross-community bridge._
- **Should `python.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._
- **Should `PythonPack` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._