# Graph Report - e2e

## Corpus Check
- 13 files · ~4,429 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 251 nodes · 460 edges · 15 communities (4 shown, 11 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 15 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- helpers.py
- terminal_session.py
- inits/conftest.py
- replays/conftest.py
- TerminalSession
- TestInterviewFlow
- TestOutcomes
- TestToolchains
- .test_a_file_holding_a_token_exits_2_names_the_field_and_never_prints_the_token
- .test_a_killed_init_is_resumed_before_any_question_and_gives_the_files_of_an_uninterrupted_run
- TestReplayOutcomes
- .test_answering_no_to_the_summary_writes_nothing
- .test_the_saved_harness_yaml_replayed_in_another_folder_gives_the_same_files
- .test_the_screens_come_in_order_and_the_setup_ends_with_a_healthy_done_screen

## God Nodes (most connected - your core abstractions)
1. `TerminalSession` - 18 edges
2. `TestOutcomes` - 12 edges
3. `TestInterviewFlow` - 12 edges
4. `generate()` - 9 edges
5. `TestToolchains` - 8 edges
6. `answer_wizard()` - 7 edges
7. `init_project()` - 7 edges
8. `write_config()` - 6 edges
9. `require()` - 6 edges
10. `run_command()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `runner()` --indirect_call--> `home()`  [INFERRED]
  replays/conftest.py → inits/conftest.py
- `number_of()` --uses--> `TerminalSession`  [INFERRED]
  inits/conftest.py → inits/terminal_session.py
- `start()` --uses--> `TerminalSession`  [INFERRED]
  inits/conftest.py → inits/terminal_session.py
- `answer_wizard()` --uses--> `TerminalSession`  [INFERRED]
  inits/conftest.py → inits/terminal_session.py
- `TestInitResume` --uses--> `TerminalSession`  [INFERRED]
  inits/test_init_resume.py → inits/terminal_session.py

## Import Cycles
- None detected.

## Communities (15 total, 11 thin omitted)

### Community 0 - "helpers.py"
Cohesion: 0.09
Nodes (8): commands_of(), generate(), plain_console(), require(), roots(), run_command(), tree(), write_config()

### Community 1 - "terminal_session.py"
Cohesion: 0.10
Nodes (5): with_token_in_description(), with_token_in_git(), with_unknown_git_host(), with_unknown_language(), without_languages()

### Community 2 - "inits/conftest.py"
Cohesion: 0.12
Nodes (10): answer_wizard(), assert_same_tree(), console_script(), home(), init_project(), number_of(), start(), starter() (+2 more)

### Community 4 - "replays/conftest.py"
Cohesion: 0.15
Nodes (8): console_script(), console_script(), git_is_installed(), harness_data(), run(), runner(), tree_of(), write_harness()

## Knowledge Gaps
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TerminalSession` connect `TerminalSession` to `terminal_session.py`, `inits/conftest.py`, `.test_a_killed_init_is_resumed_before_any_question_and_gives_the_files_of_an_uninterrupted_run`?**
  _High betweenness centrality (0.182) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `TerminalSession` (e.g. with `answer_wizard()` and `number_of()`) actually correct?**
  _`TerminalSession` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `helpers.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09462365591397849 - nodes in this community are weakly interconnected._
- **Why does `TestInterviewFlow` connect `TestInterviewFlow` to `test_interview_flow.py`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Should `terminal_session.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1032258064516129 - nodes in this community are weakly interconnected._
- **Why does `TestOutcomes` connect `TestOutcomes` to `test_interview_flow.py`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Should `inits/conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11965811965811966 - nodes in this community are weakly interconnected._