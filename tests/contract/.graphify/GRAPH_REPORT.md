# Graph Report - contract

## Corpus Check
- 82 files · ~19,357 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1095 nodes · 2195 edges · 59 communities (16 shown, 43 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 48 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- headless/conftest.py
- FakeGitHost
- FakePmToolAdapter
- RecordedGitLab
- GitHubReplay
- AiAdapterContract
- pathlib
- body
- PmAdapterContract
- FakeAiToolAdapter
- LanguagePackContract
- GitHostContract
- ForgetfulPmToolAdapter
- TestHeadlessContract
- RecordedBitbucketServer
- LimitedGitHost
- TestAdapterSuite
- TestAiAdapterContract
- FakeLanguagePack
- TestBitbucketFailure
- TestRuleLayouts
- TestBitbucketPullRequest
- interactions
- .build
- ._interview_files
- TestBitbucketStatus
- TestBitbucketContract
- TestLanguagePackContract
- an_agent_request
- install_package
- TestGitHostContract
- install_package
- TestPmAdapterContract
- RecordedBitbucketHost
- interactions
- fixture
- install_package
- GitHubReplayHandler
- RecordedHandler
- IncompleteLanguagePack
- TestBitbucketAccess
- RecordedBitbucketHandler
- TestGitHostRegistration
- ._registry
- TestBitbucketBranch
- TestLanguagePackRegistration
- author
- TestGitLabDocumentation
- TestBitbucketRegistration
- github_class
- _links

## God Nodes (most connected - your core abstractions)
1. `RecordedBitbucketServer` - 61 edges
2. `body` - 40 edges
3. `FakeGitHost` - 35 edges
4. `FakePmToolAdapter` - 28 edges
5. `RecordedGitLab` - 27 edges
6. `GitHubReplay` - 20 edges
7. `PmAdapterContract` - 19 edges
8. `AiAdapterContract` - 18 edges
9. `FakeLanguagePack` - 18 edges
10. `FakeAiToolAdapter` - 17 edges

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

## Communities (59 total, 43 thin omitted)

### Community 0 - "headless/conftest.py"
Cohesion: 0.05
Nodes (10): adapter_type(), headless_adapter(), missing_adapter(), record_path(), stand_in_environment(), stand_in_executable(), tool_case(), worktree_folder() (+2 more)

### Community 1 - "FakeGitHost"
Cohesion: 0.06
Nodes (3): FakeGitHost, IncompleteGitHost, TestGitHostContractFailures

### Community 3 - "RecordedGitLab"
Cohesion: 0.07
Nodes (8): gitlab_config(), gitlab_token(), recorded_gitlab(), RecordedGitLab, call(), TestRecordedGitLab, TestGitLabContract, TestGitLabSecrecy

### Community 4 - "GitHubReplay"
Cohesion: 0.07
Nodes (8): git_config(), harness_config(), replay(), token(), GitHubReplay, TestGitHubContract, TestDoctor, TestGitHubSecrecy

### Community 8 - "body"
Cohesion: 0.05
Nodes (38): active, allow_force_push, avatar_url, code_owner_approval_required, created_at, description, draft, expires_at (+30 more)

### Community 10 - "FakeAiToolAdapter"
Cohesion: 0.07
Nodes (4): pytest_generate_tests(), ProjectOnlyAiToolAdapter, SilentAiToolAdapter, FakeAiToolAdapter

### Community 13 - "ForgetfulPmToolAdapter"
Cohesion: 0.10
Nodes (3): ForgetfulPmToolAdapter, IncompletePmTool, TestPmAdapterContractFailures

### Community 18 - "TestAdapterSuite"
Cohesion: 0.17
Nodes (4): pytest_generate_tests(), pytest_generate_tests(), AdapterSuite, TestAdapterSuite

### Community 26 - "interactions"
Cohesion: 0.14
Nodes (13): iid, status, X-Next-Page, interactions, method, path, query, responses (+5 more)

### Community 33 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 34 - "install_package"
Cohesion: 0.24
Nodes (5): git_config(), harness_config(), install_package(), build(), site()

### Community 36 - "install_package"
Cohesion: 0.24
Nodes (5): adapter(), column_mapping(), install_package(), build(), site()

### Community 39 - "interactions"
Cohesion: 0.20
Nodes (9): interactions, method, path, query, responses, source_branch, state, username (+1 more)

### Community 40 - "fixture"
Cohesion: 0.20
Nodes (5): config(), expected_paths(), roots(), scope(), tool_id()

### Community 41 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

### Community 51 - "author"
Cohesion: 0.33
Nodes (6): id, name, state, username, web_url, author

## Knowledge Gaps
- **43 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RecordedBitbucketServer` connect `RecordedBitbucketServer` to `RecordedBitbucketHost`, `TestBitbucketAccess`, `RecordedBitbucketHandler`, `TestBitbucketBranch`, `TestBitbucketFailure`, `pydantic`, `TestBitbucketPullRequest`, `TestBitbucketStatus`, `TestBitbucketContract`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `RecordedBitbucketServer` (e.g. with `TestBitbucketAccess` and `TestBitbucketBranch`) actually correct?**
  _`RecordedBitbucketServer` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `headless/conftest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05268065268065268 - nodes in this community are weakly interconnected._
- **Why does `FakePmToolAdapter` connect `FakePmToolAdapter` to `ForgetfulPmToolAdapter`, `pm/fake/tool.py`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakeGitHost` (e.g. with `pytest_generate_tests()` and `IncompleteGitHost`) actually correct?**
  _`FakeGitHost` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakeGitHost` be split into smaller, more focused modules?**
  _Cohesion score 0.06038961038961039 - nodes in this community are weakly interconnected._
- **Why does `FakeLanguagePack` connect `FakeLanguagePack` to `IncompleteLanguagePack`, `TestLanguagePackRegistration`, `.ci_steps`, `.read_settings`, `pack/contract.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._