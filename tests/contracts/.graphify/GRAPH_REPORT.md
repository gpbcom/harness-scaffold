# Graph Report - contracts

## Corpus Check
- 16 files · ~3,922 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 285 nodes · 510 edges · 14 communities (4 shown, 10 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 15 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ai_adapters/conftest.py
- FakeAiToolAdapter
- AiAdapterContract
- LanguagePackContract
- FakeLanguagePack
- TestAiAdapterContract
- ._interview_files
- TestLanguagePackContract
- an_agent_request
- fixture
- install_package
- IncompleteLanguagePack
- TestLanguagePackRegistration

## God Nodes (most connected - your core abstractions)
1. `AiAdapterContract` - 18 edges
2. `FakeLanguagePack` - 18 edges
3. `FakeAiToolAdapter` - 17 edges
4. `LanguagePackContract` - 17 edges
5. `TestAiAdapterContract` - 12 edges
6. `TestAiAdapterContractFailures` - 10 edges
7. `TestLanguagePackContract` - 10 edges
8. `TestInterviewSkill` - 8 edges
9. `an_agent_request()` - 6 edges
10. `ProjectOnlyAiToolAdapter` - 5 edges

## Surprising Connections (you probably didn't know these)
- `TestAiAdapterContractFailures` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/ai_adapter_contract.py
- `TestAiAdapterContract` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract.py → ai_adapters/ai_adapter_contract.py
- `IncompleteLanguagePack` --uses--> `FakeLanguagePack`  [INFERRED]
  language_packs/fakes/incomplete_language_pack.py → language_packs/fakes/fake_language_pack.py
- `TestLanguagePackRegistration` --uses--> `FakeLanguagePack`  [INFERRED]
  language_packs/test_language_pack_registration.py → language_packs/fakes/fake_language_pack.py
- `TestLanguagePackContractFailures` --uses--> `LanguagePackContract`  [INFERRED]
  language_packs/test_language_pack_contract_failures.py → language_packs/language_pack_contract.py

## Import Cycles
- None detected.

## Communities (14 total, 10 thin omitted)

### Community 1 - "FakeAiToolAdapter"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), FakeAiToolAdapter, ProjectOnlyAiToolAdapter, SilentAiToolAdapter, TestAiAdapterContractFailures

### Community 9 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 10 - "fixture"
Cohesion: 0.20
Nodes (5): config(), expected_paths(), roots(), scope(), tool_id()

### Community 11 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiAdapterContract` connect `AiAdapterContract` to `ai_adapters/conftest.py`, `FakeAiToolAdapter`, `TestAiAdapterContract`?**
  _High betweenness centrality (0.220) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `AiAdapterContract` (e.g. with `TestAiAdapterContractFailures` and `TestAiAdapterContract`) actually correct?**
  _`AiAdapterContract` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `ai_adapters/conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07811447811447811 - nodes in this community are weakly interconnected._
- **Why does `LanguagePackContract` connect `LanguagePackContract` to `TestLanguagePackContract`, `IncompleteLanguagePack`, `fake_language_pack.py`?**
  _High betweenness centrality (0.192) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `FakeLanguagePack` (e.g. with `pytest_generate_tests()` and `IncompleteLanguagePack`) actually correct?**
  _`FakeLanguagePack` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakeAiToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.05731707317073171 - nodes in this community are weakly interconnected._
- **Why does `FakeLanguagePack` connect `FakeLanguagePack` to `IncompleteLanguagePack`, `TestLanguagePackRegistration`, `fake_language_pack.py`?**
  _High betweenness centrality (0.185) - this node is a cross-community bridge._