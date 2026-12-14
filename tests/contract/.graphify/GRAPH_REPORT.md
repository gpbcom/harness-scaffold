# Graph Report - contract

## Corpus Check
- 72 files · ~17,600 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 950 nodes · 1956 edges · 45 communities (11 shown, 34 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 48 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- headless/conftest.py
- FakeGitHost
- FakePmToolAdapter
- GitHubReplay
- FakeLanguagePack
- pack/contract.py
- AiAdapterContract
- PmAdapterContract
- FakeAiToolAdapter
- RecordedBitbucketHandler
- GitHostContract
- pm/fake/tool.py
- TestHeadlessContract
- ForgetfulPmToolAdapter
- LimitedGitHost
- TestAdapterSuite
- TestAiAdapterContract
- TestRuleLayouts
- TestBitbucketFailure
- TestBitbucketPullRequest
- RecordedBitbucketServer
- .build
- skill/conftest.py
- ._interview_files
- TestBitbucketContract
- TestLanguagePackContract
- an_agent_request
- TestBitbucketStatus
- install_package
- TestGitHostContract
- install_package
- TestPmAdapterContract
- RecordedBitbucketHost
- install_package
- TestBitbucketAccess
- TestGitHostRegistration
- ._registry
- TestBitbucketBranch
- TestBitbucketRegistration

## God Nodes (most connected - your core abstractions)
1. `RecordedBitbucketServer` - 60 edges
2. `FakeGitHost` - 35 edges
3. `FakePmToolAdapter` - 28 edges
4. `GitHubReplay` - 20 edges
5. `PmAdapterContract` - 19 edges
6. `AiAdapterContract` - 18 edges
7. `FakeLanguagePack` - 18 edges
8. `FakeAiToolAdapter` - 17 edges
9. `TestHeadlessContract` - 15 edges
10. `GitHostContract` - 15 edges

## Surprising Connections (you probably didn't know these)
- `pytest_generate_tests()` --uses--> `AdapterSuite`  [INFERRED]
  git/host/conftest.py → suite.py
- `pytest_generate_tests()` --uses--> `AdapterSuite`  [INFERRED]
  pm/conftest.py → suite.py
- `TestAiAdapterContract` --uses--> `AiAdapterContract`  [INFERRED]
  ai/test_contract.py → ai/contract.py
- `TestAiAdapterContractFailures` --uses--> `ProjectOnlyAiToolAdapter`  [INFERRED]
  ai/test_failures.py → ai/fake/project_only_ai_tool.py
- `TestAiAdapterContractFailures` --uses--> `SilentAiToolAdapter`  [INFERRED]
  ai/test_failures.py → ai/fake/silent_ai_tool.py

## Import Cycles
- None detected.

## Communities (45 total, 34 thin omitted)

### Community 0 - "headless/conftest.py"
Cohesion: 0.05
Nodes (10): adapter_type(), headless_adapter(), missing_adapter(), record_path(), stand_in_environment(), stand_in_executable(), tool_case(), worktree_folder() (+2 more)

### Community 1 - "FakeGitHost"
Cohesion: 0.06
Nodes (3): FakeGitHost, IncompleteGitHost, TestGitHostContractFailures

### Community 3 - "GitHubReplay"
Cohesion: 0.07
Nodes (9): git_config(), github_class(), harness_config(), replay(), token(), GitHubReplay, TestGitHubContract, TestDoctor (+1 more)

### Community 4 - "FakeLanguagePack"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), IncompleteLanguagePack, FakeLanguagePack, TestLanguagePackContractFailures, TestLanguagePackRegistration

### Community 8 - "FakeAiToolAdapter"
Cohesion: 0.07
Nodes (4): pytest_generate_tests(), ProjectOnlyAiToolAdapter, SilentAiToolAdapter, FakeAiToolAdapter

### Community 18 - "TestAdapterSuite"
Cohesion: 0.17
Nodes (4): pytest_generate_tests(), pytest_generate_tests(), AdapterSuite, TestAdapterSuite

### Community 26 - "skill/conftest.py"
Cohesion: 0.21
Nodes (6): config(), expected_paths(), pytest_generate_tests(), roots(), scope(), tool_id()

### Community 30 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 32 - "install_package"
Cohesion: 0.24
Nodes (5): git_config(), harness_config(), install_package(), build(), site()

### Community 34 - "install_package"
Cohesion: 0.24
Nodes (5): adapter(), column_mapping(), install_package(), build(), site()

### Community 37 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

## Knowledge Gaps
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FakePmToolAdapter` connect `FakePmToolAdapter` to `pm/fake/tool.py`, `ForgetfulPmToolAdapter`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `RecordedBitbucketServer` (e.g. with `TestBitbucketAccess` and `TestBitbucketBranch`) actually correct?**
  _`RecordedBitbucketServer` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `headless/conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05268065268065268 - nodes in this community are weakly interconnected._
- **Why does `FakeGitHost` connect `FakeGitHost` to `TestGitHostRegistration`, `typing`, `TestAdapterSuite`, `LimitedGitHost`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakeGitHost` (e.g. with `pytest_generate_tests()` and `IncompleteGitHost`) actually correct?**
  _`FakeGitHost` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakeGitHost` be split into smaller, more focused modules?**
  _Cohesion score 0.06038961038961039 - nodes in this community are weakly interconnected._
- **Why does `RecordedBitbucketServer` connect `RecordedBitbucketServer` to `RecordedBitbucketHost`, `TestBitbucketAccess`, `TestBitbucketBranch`, `RecordedBitbucketHandler`, `._fill`, `TestBitbucketFailure`, `TestBitbucketPullRequest`, `TestBitbucketContract`, `TestBitbucketStatus`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._