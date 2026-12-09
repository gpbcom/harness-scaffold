# Graph Report - e2e

## Corpus Check
- 7 files · ~2,784 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 160 nodes · 301 edges · 10 communities (3 shown, 7 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- helpers.py
- conftest.py
- test_toolchains.py
- TestInterviewFlow
- TestOutcomes
- TestToolchains
- .test_a_file_holding_a_token_exits_2_names_the_field_and_never_prints_the_token
- TestReplayOutcomes

## God Nodes (most connected - your core abstractions)
1. `TestOutcomes` - 12 edges
2. `TestInterviewFlow` - 12 edges
3. `generate()` - 9 edges
4. `TestToolchains` - 8 edges
5. `write_config()` - 6 edges
6. `require()` - 6 edges
7. `run_command()` - 6 edges
8. `keys_of()` - 6 edges
9. `console_script()` - 6 edges
10. `roots()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `generate()` --calls--> `require()`  [EXTRACTED]
  generations/helpers.py → generations/helpers.py  _Bridges community 1 → community 0_

## Import Cycles
- None detected.

## Communities (10 total, 7 thin omitted)

### Community 0 - "helpers.py"
Cohesion: 0.10
Nodes (7): commands_of(), generate(), plain_console(), roots(), run_command(), tree(), write_config()

### Community 1 - "conftest.py"
Cohesion: 0.13
Nodes (9): console_script(), require(), console_script(), git_is_installed(), harness_data(), run(), runner(), tree_of() (+1 more)

### Community 2 - "test_toolchains.py"
Cohesion: 0.17
Nodes (5): with_token_in_description(), with_token_in_git(), with_unknown_git_host(), with_unknown_language(), without_languages()

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TestInterviewFlow` connect `TestInterviewFlow` to `test_interview_flow.py`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Should `helpers.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09852216748768473 - nodes in this community are weakly interconnected._
- **Why does `TestOutcomes` connect `TestOutcomes` to `test_outcomes.py`?**
  _High betweenness centrality (0.153) - this node is a cross-community bridge._
- **Should `conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13 - nodes in this community are weakly interconnected._
- **Why does `TestReplayRefusals` connect `.test_a_file_holding_a_token_exits_2_names_the_field_and_never_prints_the_token` to `test_toolchains.py`?**
  _High betweenness centrality (0.130) - this node is a cross-community bridge._
- **Should `test_interview_flow.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._