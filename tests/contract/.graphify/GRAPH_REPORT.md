# Graph Report - contracts

## Corpus Check
- 36 files · ~10,352 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 681 nodes · 1305 edges · 28 communities (9 shown, 19 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 31 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- FakePmToolAdapter
- FakeGitHost
- FakeLanguagePack
- FakeAiToolAdapter
- PmAdapterContract
- pm_tool.py
- AiAdapterContract
- LanguagePackContract
- GitHostContract
- headless/conftest.py
- TestHeadlessContract
- LimitedGitHost
- TestAiAdapterContract
- ForgetfulPmToolAdapter
- ._interview_files
- TestLanguagePackContract
- an_agent_request
- install_package
- TestGitHostContract
- install_package
- TestPmAdapterContract
- install_package
- TestGitHostRegistration
- TestPmAdapterRegistration
- TestHeadlessUnavailable

## God Nodes (most connected - your core abstractions)
1. `FakeGitHost` - 35 edges
2. `FakePmToolAdapter` - 32 edges
3. `PmAdapterContract` - 19 edges
4. `AiAdapterContract` - 18 edges
5. `FakeLanguagePack` - 18 edges
6. `FakeAiToolAdapter` - 17 edges
7. `GitHostContract` - 15 edges
8. `LanguagePackContract` - 15 edges
9. `TestHeadlessContract` - 14 edges
10. `LimitedGitHost` - 14 edges

## Surprising Connections (you probably didn't know these)
- `TestAiAdapterContract` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_contract.py → ai_adapters/contract.py
- `TestAiAdapterContractFailures` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_failures.py → ai_adapters/contract.py
- `TestHeadlessContract` --uses--> `StandInTool`  [INFERRED]
  ai_adapters/headless/test_contract.py → ai_adapters/headless/stand_in_tool.py
- `pytest_generate_tests()` --uses--> `FakeGitHost`  [INFERRED]
  git_hosts/conftest.py → git_hosts/fakes/git_host.py
- `TestGitHostRegistration` --uses--> `FakeGitHost`  [INFERRED]
  git_hosts/test_registration.py → git_hosts/fakes/git_host.py

## Import Cycles
- None detected.

## Communities (28 total, 19 thin omitted)

### Community 0 - "typing"
Cohesion: 0.06
Nodes (6): config(), expected_paths(), pytest_generate_tests(), roots(), scope(), tool_id()

### Community 2 - "FakeGitHost"
Cohesion: 0.06
Nodes (3): FakeGitHost, IncompleteGitHost, TestGitHostContractFailures

### Community 3 - "FakeLanguagePack"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), IncompleteLanguagePack, FakeLanguagePack, TestLanguagePackContractFailures, TestLanguagePackRegistration

### Community 4 - "FakeAiToolAdapter"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), FakeAiToolAdapter, ProjectOnlyAiToolAdapter, SilentAiToolAdapter, TestAiAdapterContractFailures

### Community 10 - "headless/conftest.py"
Cohesion: 0.13
Nodes (9): adapter_type(), headless_adapter(), missing_adapter(), record_path(), stand_in_environment(), stand_in_executable(), tool_case(), worktree_folder() (+1 more)

### Community 19 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 20 - "install_package"
Cohesion: 0.24
Nodes (5): git_config(), harness_config(), install_package(), build(), site()

### Community 22 - "install_package"
Cohesion: 0.24
Nodes (5): adapter(), column_mapping(), install_package(), build(), site()

### Community 24 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FakePmToolAdapter` connect `FakePmToolAdapter` to `TestPmAdapterRegistration`, `pm_tool.py`, `ForgetfulPmToolAdapter`?**
  _High betweenness centrality (0.164) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakeGitHost` (e.g. with `pytest_generate_tests()` and `IncompleteGitHost`) actually correct?**
  _`FakeGitHost` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05747126436781609 - nodes in this community are weakly interconnected._
- **Why does `FakeGitHost` connect `FakeGitHost` to `TestGitHostRegistration`, `LimitedGitHost`, `git_host.py`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakePmToolAdapter` (e.g. with `pytest_generate_tests()` and `IncompletePmTool`) actually correct?**
  _`FakePmToolAdapter` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakePmToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06140350877192982 - nodes in this community are weakly interconnected._
- **Why does `PmAdapterContract` connect `PmAdapterContract` to `pm_tool.py`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._