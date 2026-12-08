# Graph Report - e2e

## Corpus Check
- 3 files · ~1,263 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 80 nodes · 129 edges · 10 communities (1 shown, 9 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- TestOutcomes
- generate
- test_toolchains.py
- TestToolchains
- require
- plain_console
- run_command
- commands_of

## God Nodes (most connected - your core abstractions)
1. `TestOutcomes` - 12 edges
2. `generate()` - 9 edges
3. `TestToolchains` - 8 edges
4. `write_config()` - 6 edges
5. `require()` - 6 edges
6. `run_command()` - 6 edges
7. `keys_of()` - 6 edges
8. `roots()` - 5 edges
9. `plain_console()` - 5 edges
10. `console_script()` - 4 edges

## Surprising Connections (you probably didn't know these)
- `run_command()` --references--> `Path`  [EXTRACTED]
  generations/helpers.py →   _Bridges community 1 → community 8_
- `generate()` --references--> `TerminalConsole`  [EXTRACTED]
  generations/helpers.py →   _Bridges community 7 → community 1_
- `generate()` --calls--> `require()`  [EXTRACTED]
  generations/helpers.py → generations/helpers.py  _Bridges community 6 → community 1_
- `run_command()` --calls--> `require()`  [EXTRACTED]
  generations/helpers.py → generations/helpers.py  _Bridges community 6 → community 8_

## Import Cycles
- None detected.

## Communities (10 total, 9 thin omitted)

### Community 1 - "generate"
Cohesion: 0.23
Nodes (4): generate(), roots(), tree(), write_config()

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TestOutcomes` connect `TestOutcomes` to `test_outcomes.py`?**
  _High betweenness centrality (0.287) - this node is a cross-community bridge._
- **Why does `TestToolchains` connect `TestToolchains` to `test_toolchains.py`?**
  _High betweenness centrality (0.179) - this node is a cross-community bridge._
- **Why does `keys_of()` connect `test_toolchains.py` to `TestToolchains`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._