# Graph Report - contracts

## Corpus Check
- 24 files · ~6,419 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 448 nodes · 829 edges · 21 communities (6 shown, 15 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 26 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- git_hosts/conftest.py
- FakeGitHost
- FakeAiToolAdapter
- FakeLanguagePack
- AiAdapterContract
- LanguagePackContract
- GitHostContract
- LimitedGitHost
- TestAiAdapterContract
- ._interview_files
- TestLanguagePackContract
- an_agent_request
- install_package
- TestGitHostContract
- TestGitHostContractFailures
- fixture
- install_package
- IncompleteLanguagePack
- TestGitHostRegistration

## God Nodes (most connected - your core abstractions)
1. `FakeGitHost` - 35 edges
2. `AiAdapterContract` - 18 edges
3. `GitHostContract` - 18 edges
4. `FakeLanguagePack` - 18 edges
5. `FakeAiToolAdapter` - 17 edges
6. `LanguagePackContract` - 17 edges
7. `LimitedGitHost` - 14 edges
8. `TestAiAdapterContract` - 12 edges
9. `TestAiAdapterContractFailures` - 10 edges
10. `TestLanguagePackContract` - 10 edges

## Surprising Connections (you probably didn't know these)
- `TestAiAdapterContractFailures` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/ai_adapter_contract.py
- `TestAiAdapterContract` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract.py → ai_adapters/ai_adapter_contract.py
- `pytest_generate_tests()` --uses--> `FakeGitHost`  [INFERRED]
  git_hosts/conftest.py → git_hosts/fakes/fake_git_host.py
- `IncompleteGitHost` --uses--> `FakeGitHost`  [INFERRED]
  git_hosts/fakes/incomplete_git_host.py → git_hosts/fakes/fake_git_host.py
- `TestGitHostContractFailures` --uses--> `FakeGitHost`  [INFERRED]
  git_hosts/test_git_host_contract_failures.py → git_hosts/fakes/fake_git_host.py

## Import Cycles
- None detected.

## Communities (21 total, 15 thin omitted)

### Community 2 - "FakeAiToolAdapter"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), FakeAiToolAdapter, ProjectOnlyAiToolAdapter, SilentAiToolAdapter, TestAiAdapterContractFailures

### Community 3 - "FakeLanguagePack"
Cohesion: 0.07
Nodes (3): pytest_generate_tests(), FakeLanguagePack, TestLanguagePackRegistration

### Community 13 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 14 - "install_package"
Cohesion: 0.24
Nodes (5): git_config(), harness_config(), install_package(), build(), site()

### Community 17 - "fixture"
Cohesion: 0.20
Nodes (5): config(), expected_paths(), roots(), scope(), tool_id()

### Community 18 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FakeGitHost` connect `FakeGitHost` to `fake_git_host.py`, `TestGitHostContractFailures`, `TestGitHostRegistration`, `LimitedGitHost`?**
  _High betweenness centrality (0.219) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakeGitHost` (e.g. with `pytest_generate_tests()` and `IncompleteGitHost`) actually correct?**
  _`FakeGitHost` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `git_hosts/conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07226107226107226 - nodes in this community are weakly interconnected._
- **Why does `AiAdapterContract` connect `AiAdapterContract` to `git_hosts/conftest.py`, `TestAiAdapterContract`, `FakeAiToolAdapter`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `AiAdapterContract` (e.g. with `TestAiAdapterContractFailures` and `TestAiAdapterContract`) actually correct?**
  _`AiAdapterContract` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakeGitHost` be split into smaller, more focused modules?**
  _Cohesion score 0.0782608695652174 - nodes in this community are weakly interconnected._
- **Why does `GitHostContract` connect `GitHostContract` to `fake_git_host.py`, `TestGitHostContractFailures`, `TestGitHostRegistration`, `TestGitHostContract`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._