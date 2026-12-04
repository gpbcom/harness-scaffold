# Graph Report - contracts

## Corpus Check
- 7 files · ~1,823 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 134 nodes · 224 edges · 6 communities (2 shown, 4 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- AiAdapterContract
- FakeAiToolAdapter
- conftest.py
- TestAiAdapterContract
- TestAiAdapterContractFailures

## God Nodes (most connected - your core abstractions)
1. `AiAdapterContract` - 18 edges
2. `FakeAiToolAdapter` - 17 edges
3. `TestAiAdapterContract` - 12 edges
4. `TestAiAdapterContractFailures` - 10 edges
5. `an_agent_request()` - 6 edges
6. `ProjectOnlyAiToolAdapter` - 5 edges
7. `SilentAiToolAdapter` - 5 edges
8. `pytest_generate_tests()` - 3 edges
9. `harness_config()` - 3 edges
10. `project_folder()` - 3 edges

## Surprising Connections (you probably didn't know these)
- `TestAiAdapterContractFailures` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/ai_adapter_contract.py
- `TestAiAdapterContract` --uses--> `AiAdapterContract`  [INFERRED]
  ai_adapters/test_ai_adapter_contract.py → ai_adapters/ai_adapter_contract.py
- `pytest_generate_tests()` --uses--> `FakeAiToolAdapter`  [INFERRED]
  ai_adapters/conftest.py → ai_adapters/fakes/fake_ai_tool_adapter.py
- `TestAiAdapterContractFailures` --uses--> `FakeAiToolAdapter`  [INFERRED]
  ai_adapters/test_ai_adapter_contract_failures.py → ai_adapters/fakes/fake_ai_tool_adapter.py
- `ProjectOnlyAiToolAdapter` --inherits--> `FakeAiToolAdapter`  [EXTRACTED]
  ai_adapters/fakes/project_only_ai_tool_adapter.py → ai_adapters/fakes/fake_ai_tool_adapter.py

## Import Cycles
- None detected.

## Communities (6 total, 4 thin omitted)

### Community 3 - "conftest.py"
Cohesion: 0.14
Nodes (5): an_agent_request(), harness_config(), home_folder(), project_folder(), pytest_generate_tests()

### Community 5 - "TestAiAdapterContractFailures"
Cohesion: 0.14
Nodes (3): ProjectOnlyAiToolAdapter, SilentAiToolAdapter, TestAiAdapterContractFailures

## Knowledge Gaps
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AiAdapterContract` connect `AiAdapterContract` to `fake_ai_tool_adapter.py`, `TestAiAdapterContract`, `TestAiAdapterContractFailures`?**
  _High betweenness centrality (0.476) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `AiAdapterContract` (e.g. with `TestAiAdapterContractFailures` and `TestAiAdapterContract`) actually correct?**
  _`AiAdapterContract` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `AiAdapterContract` be split into smaller, more focused modules?**
  _Cohesion score 0.12298387096774194 - nodes in this community are weakly interconnected._
- **Why does `FakeAiToolAdapter` connect `FakeAiToolAdapter` to `fake_ai_tool_adapter.py`, `conftest.py`, `TestAiAdapterContractFailures`?**
  _High betweenness centrality (0.345) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `FakeAiToolAdapter` (e.g. with `pytest_generate_tests()` and `TestAiAdapterContractFailures`) actually correct?**
  _`FakeAiToolAdapter` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `fake_ai_tool_adapter.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13756613756613756 - nodes in this community are weakly interconnected._
- **Why does `TestAiAdapterContractFailures` connect `TestAiAdapterContractFailures` to `AiAdapterContract`, `fake_ai_tool_adapter.py`, `FakeAiToolAdapter`?**
  _High betweenness centrality (0.331) - this node is a cross-community bridge._