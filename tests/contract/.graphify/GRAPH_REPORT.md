# Graph Report - contract

## Corpus Check
- 87 files · ~20,899 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1174 nodes · 2371 edges · 65 communities (17 shown, 48 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 53 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- FakeGitHost
- FakePmToolAdapter
- GitHubReplay
- RecordedGitLab
- headless/conftest.py
- recorded/server.py
- body
- LimitedGitHost
- ai/fake/tool.py
- PmAdapterContract
- TestHeadlessContract
- AiAdapterContract
- LanguagePackContract
- GitHostContract
- ForgetfulPmToolAdapter
- plain/conftest.py
- RecordedBitbucketServer
- TestPlainGitContract
- FakeAiToolAdapter
- TestAiAdapterContract
- FakeLanguagePack
- TestBitbucketFailure
- TestBitbucketPullRequest
- interactions
- .build
- TestPlainGitDone
- skill/conftest.py
- ._interview_files
- TestAiAdapterContractFailures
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
- TestPlainGitBranches
- install_package
- IncompleteLanguagePack
- TestBitbucketAccess
- TestPlainGitPush
- TestGitHostRegistration
- ._registry
- TestBitbucketBranch
- TestLanguagePackRegistration
- author
- TestGitLabDocumentation
- SilentAiToolAdapter
- TestBitbucketRegistration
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
- `TestAiAdapterContractFailures` --uses--> `AiAdapterContract`  [INFERRED]
  ai/test_failures.py → ai/contract.py
- `TestAiAdapterContractFailures` --uses--> `SilentAiToolAdapter`  [INFERRED]
  ai/test_failures.py → ai/fake/silent_ai_tool.py

## Import Cycles
- None detected.

## Communities (65 total, 48 thin omitted)

### Community 0 - "FakeGitHost"
Cohesion: 0.06
Nodes (3): FakeGitHost, IncompleteGitHost, TestGitHostContractFailures

### Community 2 - "GitHubReplay"
Cohesion: 0.07
Nodes (9): git_config(), github_class(), harness_config(), replay(), token(), GitHubReplay, TestGitHubContract, TestDoctor (+1 more)

### Community 3 - "RecordedGitLab"
Cohesion: 0.07
Nodes (8): gitlab_config(), gitlab_token(), recorded_gitlab(), RecordedGitLab, call(), TestRecordedGitLab, TestGitLabContract, TestGitLabSecrecy

### Community 4 - "headless/conftest.py"
Cohesion: 0.11
Nodes (9): adapter_type(), headless_adapter(), missing_adapter(), record_path(), stand_in_environment(), stand_in_executable(), tool_case(), worktree_folder() (+1 more)

### Community 5 - "recorded/server.py"
Cohesion: 0.08
Nodes (3): RecordedBitbucketHandler, GitHubReplayHandler, RecordedHandler

### Community 6 - "body"
Cohesion: 0.05
Nodes (38): active, allow_force_push, avatar_url, code_owner_approval_required, created_at, description, draft, expires_at (+30 more)

### Community 7 - "LimitedGitHost"
Cohesion: 0.09
Nodes (5): pytest_generate_tests(), LimitedGitHost, pytest_generate_tests(), AdapterSuite, TestAdapterSuite

### Community 15 - "ForgetfulPmToolAdapter"
Cohesion: 0.10
Nodes (3): ForgetfulPmToolAdapter, IncompletePmTool, TestPmAdapterContractFailures

### Community 18 - "plain/conftest.py"
Cohesion: 0.15
Nodes (10): bare(), clone(), commit(), git(), lonely(), make_adapter(), build(), offline() (+2 more)

### Community 29 - "interactions"
Cohesion: 0.14
Nodes (13): iid, status, X-Next-Page, interactions, method, path, query, responses (+5 more)

### Community 33 - "skill/conftest.py"
Cohesion: 0.21
Nodes (6): config(), expected_paths(), pytest_generate_tests(), roots(), scope(), tool_id()

### Community 39 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 40 - "install_package"
Cohesion: 0.24
Nodes (5): git_config(), harness_config(), install_package(), build(), site()

### Community 42 - "install_package"
Cohesion: 0.24
Nodes (5): adapter(), column_mapping(), install_package(), build(), site()

### Community 45 - "interactions"
Cohesion: 0.20
Nodes (9): interactions, method, path, query, responses, source_branch, state, username (+1 more)

### Community 47 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

### Community 56 - "author"
Cohesion: 0.33
Nodes (6): id, name, state, username, web_url, author

## Knowledge Gaps
- **48 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RecordedBitbucketServer` connect `RecordedBitbucketServer` to `TestBitbucketStatus`, `recorded/server.py`, `TestBitbucketContract`, `RecordedBitbucketHost`, `TestBitbucketAccess`, `TestBitbucketBranch`, `TestBitbucketFailure`, `TestBitbucketPullRequest`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `RecordedBitbucketServer` (e.g. with `TestBitbucketAccess` and `TestBitbucketBranch`) actually correct?**
  _`RecordedBitbucketServer` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakeGitHost` be split into smaller, more focused modules?**
  _Cohesion score 0.05889724310776942 - nodes in this community are weakly interconnected._
- **Why does `FakePmToolAdapter` connect `FakePmToolAdapter` to `pm/fake/tool.py`, `ForgetfulPmToolAdapter`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `FakeGitHost` (e.g. with `pytest_generate_tests()` and `IncompleteGitHost`) actually correct?**
  _`FakeGitHost` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `FakePmToolAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.06464646464646465 - nodes in this community are weakly interconnected._
- **Why does `FakeGitHost` connect `FakeGitHost` to `host.py`, `TestGitHostRegistration`, `LimitedGitHost`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._