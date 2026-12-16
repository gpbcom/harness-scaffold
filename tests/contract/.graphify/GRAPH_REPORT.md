# Graph Report - contract

## Corpus Check
- 98 files · ~26,877 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1367 nodes · 2984 edges · 65 communities (18 shown, 47 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 55 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RecordedJiraApi
- FakeGitHost
- test_board.py
- GitHubReplay
- FakePmToolAdapter
- RecordedGitLab
- FakeLanguagePack
- pack/contract.py
- LimitedGitHost
- body
- PmAdapterContract
- headless/conftest.py
- AiAdapterContract
- GitHostContract
- plain/conftest.py
- TestHeadlessContract
- RecordedBitbucketServer
- TestPlainGitContract
- ._adapter
- TestRecordedJiraApi
- FakeAiToolAdapter
- TestAiAdapterContract
- TestBitbucketFailure
- TestRuleLayouts
- TestBitbucketPullRequest
- ForgetfulPmToolAdapter
- interactions
- ._adapter
- .build
- TestPlainGitDone
- skill/conftest.py
- ._interview_files
- TestAiAdapterContractFailures
- TestBitbucketStatus
- TestBitbucketContract
- ._registry
- TestLanguagePackContract
- an_agent_request
- install_package
- TestGitHostContract
- install_package
- TestPmAdapterContract
- RecordedBitbucketHost
- interactions
- RecordedHandler
- TestPlainGitBranches
- install_package
- StandInJiraHandler
- TestBitbucketAccess
- RecordedBitbucketHandler
- TestPlainGitPush
- TestBitbucketBranch
- TestHeadlessUnavailable
- author
- TestOfflineFixture
- SilentAiToolAdapter
- TestGitLabDocumentation
- _links

## God Nodes (most connected - your core abstractions)
1. `RecordedJiraApi` - 104 edges
2. `RecordedBitbucketServer` - 61 edges
3. `body` - 40 edges
4. `FakeGitHost` - 35 edges
5. `TestJiraBoard` - 32 edges
6. `FakePmToolAdapter` - 28 edges
7. `RecordedGitLab` - 27 edges
8. `GitHubReplay` - 20 edges
9. `PmAdapterContract` - 19 edges
10. `AiAdapterContract` - 18 edges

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

## Communities (65 total, 47 thin omitted)

### Community 0 - "RecordedJiraApi"
Cohesion: 0.08
Nodes (3): RecordedJiraApi, TestJiraBoard, TestJiraWorkflow

### Community 1 - "FakeGitHost"
Cohesion: 0.05
Nodes (4): FakeGitHost, IncompleteGitHost, TestGitHostContractFailures, TestGitHostRegistration

### Community 2 - "test_board.py"
Cohesion: 0.07
Nodes (8): IncompletePmTool, jira_api(), jira_api_with(), jira_environment(), jira_mapping(), no_proxy(), TestJiraRegistration, TestPmAdapterContractFailures

### Community 3 - "GitHubReplay"
Cohesion: 0.06
Nodes (10): git_config(), github_class(), harness_config(), replay(), token(), GitHubReplayHandler, GitHubReplay, TestGitHubContract (+2 more)

### Community 6 - "RecordedGitLab"
Cohesion: 0.07
Nodes (8): gitlab_config(), gitlab_token(), recorded_gitlab(), RecordedGitLab, call(), TestRecordedGitLab, TestGitLabContract, TestGitLabSecrecy

### Community 7 - "FakeLanguagePack"
Cohesion: 0.06
Nodes (5): pytest_generate_tests(), IncompleteLanguagePack, FakeLanguagePack, TestLanguagePackContractFailures, TestLanguagePackRegistration

### Community 9 - "LimitedGitHost"
Cohesion: 0.08
Nodes (5): pytest_generate_tests(), LimitedGitHost, pytest_generate_tests(), AdapterSuite, TestAdapterSuite

### Community 10 - "body"
Cohesion: 0.05
Nodes (38): active, allow_force_push, avatar_url, code_owner_approval_required, created_at, description, draft, expires_at (+30 more)

### Community 12 - "headless/conftest.py"
Cohesion: 0.11
Nodes (9): adapter_type(), headless_adapter(), missing_adapter(), record_path(), stand_in_environment(), stand_in_executable(), tool_case(), worktree_folder() (+1 more)

### Community 17 - "plain/conftest.py"
Cohesion: 0.14
Nodes (14): bare(), clone(), commit(), git(), lonely(), make_adapter(), build(), offline() (+6 more)

### Community 31 - "interactions"
Cohesion: 0.14
Nodes (13): iid, status, X-Next-Page, interactions, method, path, query, responses (+5 more)

### Community 35 - "skill/conftest.py"
Cohesion: 0.21
Nodes (6): config(), expected_paths(), pytest_generate_tests(), roots(), scope(), tool_id()

### Community 42 - "an_agent_request"
Cohesion: 0.20
Nodes (4): an_agent_request(), harness_config(), home_folder(), project_folder()

### Community 43 - "install_package"
Cohesion: 0.24
Nodes (5): git_config(), harness_config(), install_package(), build(), site()

### Community 45 - "install_package"
Cohesion: 0.24
Nodes (5): adapter(), column_mapping(), install_package(), build(), site()

### Community 48 - "interactions"
Cohesion: 0.20
Nodes (9): interactions, method, path, query, responses, source_branch, state, username (+1 more)

### Community 51 - "install_package"
Cohesion: 0.27
Nodes (5): harness_config(), install_package(), build(), project_folder(), site()

### Community 59 - "author"
Cohesion: 0.33
Nodes (6): id, name, state, username, web_url, author

## Knowledge Gaps
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RecordedJiraApi` connect `RecordedJiraApi` to `._adapter`, `test_board.py`, `pydantic`, `._adapter`, `TestRecordedJiraApi`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `RecordedBitbucketServer` (e.g. with `TestBitbucketAccess` and `TestBitbucketBranch`) actually correct?**
  _`RecordedBitbucketServer` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `RecordedJiraApi` be split into smaller, more focused modules?**
  _Cohesion score 0.07741147741147741 - nodes in this community are weakly interconnected._
- **Why does `RecordedBitbucketServer` connect `RecordedBitbucketServer` to `TestBitbucketStatus`, `TestBitbucketContract`, `RecordedBitbucketHost`, `pydantic`, `TestBitbucketAccess`, `RecordedBitbucketHandler`, `TestBitbucketBranch`, `TestBitbucketFailure`, `TestBitbucketPullRequest`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Should `FakeGitHost` be split into smaller, more focused modules?**
  _Cohesion score 0.05257936507936508 - nodes in this community are weakly interconnected._
- **Why does `FakeGitHost` connect `FakeGitHost` to `LimitedGitHost`, `typing`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Should `test_board.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06610259122157588 - nodes in this community are weakly interconnected._