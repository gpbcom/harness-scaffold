# Graph Report - contracts

## Corpus Check
- 36 files · ~10,352 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 681 nodes · 1313 edges · 28 communities (10 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 39 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- FakePmToolAdapter
- FakeGitHost
- FakeLanguagePack
- FakeAiToolAdapter
- PmAdapterContract
- AiAdapterContract
- LanguagePackContract
- GitHostContract
- TestPmAdapterContractFailures
- headless/conftest.py
- TestHeadlessContract
- LimitedGitHost
- interview_skills/conftest.py
- TestAiAdapterContract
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
3. `PmAdapterContract` - 22 edges
4. `AiAdapterContract` - 18 edges
5. `GitHostContract` - 18 edges
6. `FakeLanguagePack` - 18 edges
7. `FakeAiToolAdapter` - 17 edges
8. `LanguagePackContract` - 17 edges
9. `TestHeadlessContract` - 14 edges
10. `LimitedGitHost` - 14 edges

## Surprising Connections (you probably didn't know these)
- `TestAiAdapterContractFailures` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/ai_adapter_contract.py
- `TestAiAdapterContract` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract.py → ai_adapters/ai_adapter_contract.py
- `TestHeadlessContract` --uses--> `StandInTool`  [INFERRED]
  ai_adapters/headless/test_headless_contract.py → ai_adapters/headless/stand_in_tool.py
- `pytest_generate_tests()` --uses--> `FakeGitHost`  [INFERRED]
  git_hosts/conftest.py → git_hosts/fakes/fake_git_host.py
- `TestGitHostRegistration` --uses--> `FakeGitHost`  [INFERRED]
  git_hosts/test_git_host_registration.py → git_hosts/fakes/fake_git_host.py

## Import Cycles
- None detected.

## Communities (28 total, 18 thin omitted)

### Community 2 - "FakeGitHost"
Cohesion: 0.06
Nodes (3): FakeGitHost, IncompleteGitHost, TestGitHostContractFailures

### Community 3 - "FakeLanguagePack"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), FakeLanguagePack, IncompleteLanguagePack, TestLanguagePackContractFailures, TestLanguagePackRegistration

### Community 4 - "FakeAiToolAdapter"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), FakeAiToolAdapter, ProjectOnlyAiToolAdapter, SilentAiToolAdapter, TestAiAdapterContractFailures

### Community 9 - "TestPmAdapterContractFailures"
Cohesion: 0.10
Nodes (3): ForgetfulPmToolAdapter, IncompletePmTool, TestPmAdapterContractFailures

### Community 10 - "headless/conftest.py"
Cohesion: 0.13
Nodes (9): adapter_type(), headless_adapter(), missing_adapter(), record_path(), stand_in_environment(), stand_in_executable(), tool_case(), worktree_folder() (+1 more)

### Community 13 - "interview_skills/conftest.py"
Cohesion: 0.11
Nodes (6): config(), expected_paths(), pytest_generate_tests(), roots(), scope(), tool_id()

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
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FakePmToolAdapter` connect `FakePmToolAdapter` to `typing`, `TestPmAdapterContractFailures`, `TestPmAdapterRegistration`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakeGitHost` (e.g. with `pytest_generate_tests()` and `IncompleteGitHost`) actually correct?**
  _`FakeGitHost` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05873340143003064 - nodes in this community are weakly interconnected._
- **Why does `FakeGitHost` connect `FakeGitHost` to `TestGitHostRegistration`, `LimitedGitHost`, `fake_git_host.py`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakePmToolAdapter` (e.g. with `pytest_generate_tests()` and `IncompletePmTool`) actually correct?**
  _`FakePmToolAdapter` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakePmToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06140350877192982 - nodes in this community are weakly interconnected._
- **Why does `PmAdapterContract` connect `PmAdapterContract` to `typing`, `TestPmAdapterContractFailures`, `TestPmAdapterRegistration`, `TestPmAdapterContract`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._