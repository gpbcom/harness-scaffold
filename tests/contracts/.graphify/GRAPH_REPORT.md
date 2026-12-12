# Graph Report - contracts

## Corpus Check
- 32 files · ~9,231 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 622 nodes · 1172 edges · 29 communities (8 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 37 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- typing
- FakePmToolAdapter
- FakeGitHost
- FakeLanguagePack
- GitHostContract
- PmAdapterContract
- AiAdapterContract
- LanguagePackContract
- TestPmAdapterContractFailures
- LimitedGitHost
- test_interview_skill.py
- TestAiAdapterContract
- FakeAiToolAdapter
- TestLanguagePackContract
- an_agent_request
- install_package
- TestGitHostContract
- install_package
- TestPmAdapterContract
- install_package
- TestAiAdapterContractFailures
- TestGitHostRegistration
- TestPmAdapterRegistration
- SilentAiToolAdapter
- ProjectOnlyAiToolAdapter

## God Nodes (most connected - your core abstractions)
1. `FakeGitHost` - 35 edges
2. `FakePmToolAdapter` - 32 edges
3. `PmAdapterContract` - 22 edges
4. `AiAdapterContract` - 18 edges
5. `GitHostContract` - 18 edges
6. `FakeLanguagePack` - 18 edges
7. `FakeAiToolAdapter` - 17 edges
8. `LanguagePackContract` - 17 edges
9. `LimitedGitHost` - 14 edges
10. `TestAiAdapterContract` - 12 edges

## Surprising Connections (you probably didn't know these)
- `TestAiAdapterContractFailures` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/ai_adapter_contract.py
- `TestAiAdapterContract` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract.py → ai_adapters/ai_adapter_contract.py
- `TestAiAdapterContractFailures` --uses--> `FakeAiToolAdapter`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/fakes/fake_ai_tool.py
- `TestAiAdapterContractFailures` --uses--> `ProjectOnlyAiToolAdapter`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/fakes/project_only_ai_tool.py
- `TestAiAdapterContractFailures` --uses--> `SilentAiToolAdapter`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/fakes/silent_ai_tool.py

## Import Cycles
- None detected.

## Communities (29 total, 21 thin omitted)

### Community 0 - "typing"
Cohesion: 0.05
Nodes (6): config(), expected_paths(), pytest_generate_tests(), roots(), scope(), tool_id()

### Community 3 - "FakeLanguagePack"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), FakeLanguagePack, IncompleteLanguagePack, TestLanguagePackContractFailures, TestLanguagePackRegistration

### Community 4 - "GitHostContract"
Cohesion: 0.09
Nodes (3): IncompleteGitHost, GitHostContract, TestGitHostContractFailures

### Community 8 - "TestPmAdapterContractFailures"
Cohesion: 0.10
Nodes (3): ForgetfulPmToolAdapter, IncompletePmTool, TestPmAdapterContractFailures

### Community 16 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 17 - "install_package"
Cohesion: 0.24
Nodes (5): git_config(), harness_config(), install_package(), build(), site()

### Community 19 - "install_package"
Cohesion: 0.24
Nodes (5): adapter(), column_mapping(), install_package(), build(), site()

### Community 21 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

## Knowledge Gaps
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FakePmToolAdapter` connect `FakePmToolAdapter` to `typing`, `TestPmAdapterContractFailures`, `TestPmAdapterRegistration`?**
  _High betweenness centrality (0.179) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakeGitHost` (e.g. with `pytest_generate_tests()` and `IncompleteGitHost`) actually correct?**
  _`FakeGitHost` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.05459770114942529 - nodes in this community are weakly interconnected._
- **Why does `FakeGitHost` connect `FakeGitHost` to `typing`, `LimitedGitHost`, `GitHostContract`, `TestGitHostRegistration`?**
  _High betweenness centrality (0.158) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakePmToolAdapter` (e.g. with `pytest_generate_tests()` and `IncompletePmTool`) actually correct?**
  _`FakePmToolAdapter` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakePmToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06140350877192982 - nodes in this community are weakly interconnected._
- **Why does `PmAdapterContract` connect `PmAdapterContract` to `typing`, `TestPmAdapterContractFailures`, `TestPmAdapterContract`, `TestPmAdapterRegistration`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._