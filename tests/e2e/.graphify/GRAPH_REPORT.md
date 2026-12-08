# Graph Report - e2e

## Corpus Check
- 4 files · ~1,863 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 111 nodes · 194 edges · 7 communities (2 shown, 5 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- helpers.py
- TestInterviewFlow
- TestOutcomes
- TestToolchains
- generate

## God Nodes (most connected - your core abstractions)
1. `TestOutcomes` - 12 edges
2. `TestInterviewFlow` - 12 edges
3. `generate()` - 9 edges
4. `TestToolchains` - 8 edges
5. `write_config()` - 6 edges
6. `require()` - 6 edges
7. `run_command()` - 6 edges
8. `keys_of()` - 6 edges
9. `roots()` - 5 edges
10. `plain_console()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `write_config()` --calls--> `yaml`  [EXTRACTED]
  generations/helpers.py →   _Bridges community 5 → community 1_
- `run_command()` --references--> `Path`  [EXTRACTED]
  generations/helpers.py →   _Bridges community 5 → community 0_

## Import Cycles
- None detected.

## Communities (7 total, 5 thin omitted)

### Community 0 - "helpers.py"
Cohesion: 0.11
Nodes (5): commands_of(), console_script(), plain_console(), require(), run_command()

### Community 5 - "generate"
Cohesion: 0.25
Nodes (4): generate(), roots(), tree(), write_config()

## Knowledge Gaps
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TestInterviewFlow` connect `TestInterviewFlow` to `test_interview_flow.py`?**
  _High betweenness centrality (0.227) - this node is a cross-community bridge._
- **Should `helpers.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10869565217391304 - nodes in this community are weakly interconnected._
- **Why does `TestOutcomes` connect `TestOutcomes` to `test_outcomes.py`?**
  _High betweenness centrality (0.215) - this node is a cross-community bridge._
- **Should `test_interview_flow.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09420289855072464 - nodes in this community are weakly interconnected._
- **Why does `TestToolchains` connect `TestToolchains` to `test_interview_flow.py`?**
  _High betweenness centrality (0.133) - this node is a cross-community bridge._