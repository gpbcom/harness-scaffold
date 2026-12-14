# Graph Report - contract

## Corpus Check
- 45 files · ~12,671 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 783 nodes · 1534 edges · 36 communities (12 shown, 24 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 36 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- FakeGitHost
- FakePmToolAdapter
- GitHubReplay
- FakeLanguagePack
- FakeAiToolAdapter
- PmAdapterContract
- AiAdapterContract
- headless/conftest.py
- LanguagePackContract
- GitHostContract
- ForgetfulPmToolAdapter
- TestHeadlessContract
- LimitedGitHost
- TestAdapterSuite
- TestAiAdapterContract
- TestRuleLayouts
- ._interview_files
- TestLanguagePackContract
- an_agent_request
- install_package
- TestGitHostContract
- skill/conftest.py
- install_package
- TestPmAdapterContract
- fixture
- install_package
- TestGitHostRegistration
- ._registry
- TestHeadlessUnavailable

## God Nodes (most connected - your core abstractions)
1. `FakeGitHost` - 35 edges
2. `FakePmToolAdapter` - 28 edges
3. `GitHubReplay` - 19 edges
4. `PmAdapterContract` - 19 edges
5. `AiAdapterContract` - 18 edges
6. `FakeLanguagePack` - 18 edges
7. `FakeAiToolAdapter` - 17 edges
8. `TestHeadlessContract` - 15 edges
9. `GitHostContract` - 15 edges
10. `LanguagePackContract` - 15 edges

## Surprising Connections (you probably didn't know these)
- `pytest_generate_tests()` --uses--> `AdapterSuite`  [INFERRED]
  git/host/conftest.py → suite.py
- `pytest_generate_tests()` --uses--> `AdapterSuite`  [INFERRED]
  pm/conftest.py → suite.py
- `TestAiAdapterContract` --uses--> `AiAdapterContract`  [INFERRED]
  ai/test_contract.py → ai/contract.py
- `TestAiAdapterContractFailures` --uses--> `AiAdapterContract`  [INFERRED]
  ai/test_failures.py → ai/contract.py
- `TestHeadlessContract` --uses--> `StandInTool`  [INFERRED]
  ai/headless/test_contract.py → ai/headless/stand_in_tool.py

## Import Cycles
- None detected.

## Communities (36 total, 24 thin omitted)

### Community 0 - "FakeGitHost"
Cohesion: 0.06
Nodes (3): FakeGitHost, IncompleteGitHost, TestGitHostContractFailures

### Community 2 - "GitHubReplay"
Cohesion: 0.07
Nodes (9): git_config(), github_class(), harness_config(), replay(), token(), GitHubReplayHandler, GitHubReplay, TestGitHubContract (+1 more)

### Community 3 - "FakeLanguagePack"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), IncompleteLanguagePack, FakeLanguagePack, TestLanguagePackContractFailures, TestLanguagePackRegistration

### Community 4 - "FakeAiToolAdapter"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), ProjectOnlyAiToolAdapter, SilentAiToolAdapter, FakeAiToolAdapter, TestAiAdapterContractFailures

### Community 8 - "headless/conftest.py"
Cohesion: 0.11
Nodes (9): adapter_type(), headless_adapter(), missing_adapter(), record_path(), stand_in_environment(), stand_in_executable(), tool_case(), worktree_folder() (+1 more)

### Community 12 - "ForgetfulPmToolAdapter"
Cohesion: 0.10
Nodes (3): ForgetfulPmToolAdapter, IncompletePmTool, TestPmAdapterContractFailures

### Community 17 - "TestAdapterSuite"
Cohesion: 0.17
Nodes (4): pytest_generate_tests(), pytest_generate_tests(), AdapterSuite, TestAdapterSuite

### Community 23 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 24 - "install_package"
Cohesion: 0.24
Nodes (5): git_config(), harness_config(), install_package(), build(), site()

### Community 27 - "install_package"
Cohesion: 0.24
Nodes (5): adapter(), column_mapping(), install_package(), build(), site()

### Community 30 - "fixture"
Cohesion: 0.20
Nodes (5): config(), expected_paths(), roots(), scope(), tool_id()

### Community 31 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

## Knowledge Gaps
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FakePmToolAdapter` connect `FakePmToolAdapter` to `ForgetfulPmToolAdapter`, `pm/fake/tool.py`?**
  _High betweenness centrality (0.132) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakeGitHost` (e.g. with `pytest_generate_tests()` and `IncompleteGitHost`) actually correct?**
  _`FakeGitHost` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakeGitHost` be split into smaller, more focused modules?**
  _Cohesion score 0.05889724310776942 - nodes in this community are weakly interconnected._
- **Why does `FakeGitHost` connect `FakeGitHost` to `LimitedGitHost`, `TestAdapterSuite`, `TestGitHostRegistration`, `host.py`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._
- **Should `FakePmToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06464646464646465 - nodes in this community are weakly interconnected._
- **Why does `PmAdapterContract` connect `PmAdapterContract` to `pm/fake/tool.py`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Should `GitHubReplay` be split into smaller, more focused modules?**
  _Cohesion score 0.07358156028368794 - nodes in this community are weakly interconnected._