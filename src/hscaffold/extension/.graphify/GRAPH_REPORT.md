# Graph Report - extension

## Corpus Check
- 205 files · ~104,604 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3492 nodes · 6245 edges · 311 communities (19 shown, 292 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 49 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NotionAdapter
- NoToolAdapter
- SEPackSourceError
- GitHubApiClient
- ai/tool.py
- IssueFields
- GitHubClient
- NotionPage
- GitLabApi
- PackStore
- TrelloApi
- LanguagePack
- BitbucketPullRequests
- BitbucketApi
- MergeRequestReader
- PlainRepository
- NotionClient
- TrelloAdapter
- ToolVersionProbe
- LinearIssueReader
- NotionDatabase
- ShortcutStoryReader
- TypeScriptCodeItemScanner
- GitHubProjectAdapter
- AgentOutputReader
- TrelloBoard
- LinearGraphqlClient
- Registry
- BitbucketStatuses
- JiraClient
- ClaudeCodeAdapter
- CodexAdapter
- PipelineJobReader
- LinearAdapter
- ShortcutRestClient
- ProviderCatalogFile
- PackSource
- RuleLayout
- AiToolAdapter
- anthropic.yaml
- google.yaml
- openai.yaml
- EslintSettingReader
- TypeScriptPack
- CursorAdapter
- bug-report.yml
- feature-request.yml
- CardDescription
- PackRepository
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- BitbucketAccounts
- GitHostAdapter
- PlainGitAdapter
- Toolset
- EntryPointScanner
- TypeScriptToolchain
- GeminiAdapter
- BitbucketRestrictions
- TsconfigSettingReader
- PackLockFile
- CodexOutputReader
- BitbucketAdapter
- BranchPush
- TransitionWalk
- ProjectToolAdapter
- AntigravityAdapter
- ProtectedBranchReader
- models
- checks
- PythonRuleCatalog
- checks
- TypeScriptSkeleton
- ContractVerifier
- TagSignature
- ShortcutAdapter
- PythonPack
- HostResolver
- PrettierSettingReader
- SettingReader
- AntigravityRuleCheck
- BitbucketBranches
- options
- templates
- CursorOutputReader
- templates
- templates
- GitHubAdapter
- PmToolLookup
- PackManifestFile
- GitLabAdapter
- JiraAdapter
- topics
- TypeScriptRuleCatalog
- ClaudeCodeRuleLayout
- CursorRuleLayout
- GeminiRuleLayout
- rules
- rules
- vendor.yaml

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 56 edges
2. `AiToolAdapter` - 53 edges
3. `ShortcutAdapter` - 51 edges
4. `GitHostAdapter` - 50 edges
5. `NotionAdapter` - 44 edges
6. `JiraAdapter` - 43 edges
7. `LinearAdapter` - 43 edges
8. `TrelloAdapter` - 42 edges
9. `GitLabAdapter` - 41 edges
10. `GitHubAdapter` - 40 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `ProviderCatalogFile`  [INFERRED]
  adapter/ai/tool.py → catalog/provider/provider.py
- `HostResolver` --uses--> `Registry`  [INFERRED]
  adapter/lookup/lookup.py → registry/registry.py
- `PmToolLookup` --uses--> `Registry`  [INFERRED]
  adapter/lookup/tool_lookup.py → registry/registry.py
- `Toolset` --uses--> `Registry`  [INFERRED]
  adapter/lookup/toolset/toolset.py → registry/registry.py
- `AntigravityAdapter` --uses--> `AntigravityOutputReader`  [INFERRED]
  adapter/ai/antigravity/antigravity.py → adapter/ai/antigravity/output/output.py

## Import Cycles
- None detected.

## Communities (311 total, 292 thin omitted)

### Community 4 - "SEPackSourceError"
Cohesion: 0.06
Nodes (21): SECatalogError, SECatalogInvalid, SECatalogMissing, SECatalogUnparsable, SECatalogUnreadable, SERegistryContractError, SERegistryDuplicateNameError, SERegistryError (+13 more)

### Community 12 - "PackStore"
Cohesion: 0.07
Nodes (3): NeutralityCheck, ContentDigest, PackStore

### Community 54 - "anthropic.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 55 - "google.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 56 - "openai.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 61 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 62 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 68 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, JsonEnvelopeReader, GeminiOutputReader

### Community 101 - "models"
Cohesion: 0.15
Nodes (12): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, tiers (+4 more)

### Community 102 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 104 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 136 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 137 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 139 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 140 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 162 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 200 - "rules"
Cohesion: 0.40
Nodes (4): rules, family, name, statement

### Community 201 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

### Community 207 - "vendor.yaml"
Cohesion: 0.50
Nodes (3): models, providers, tools

## Knowledge Gaps
- **292 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `GitLabAdapter`, `.current_account`, `.__init__`, `.merge_pull_request`, `gitlab.py`, `.push_branch`, `.set_branch_protection`, `PlainGitAdapter`, `GitHubAdapter`, `.start_workflow`, `.pipeline_files`, `.check_access`, `.create_issue`, `BitbucketAdapter`, `.delete_branch`, `HostResolver`, `Degradation`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `AiToolAdapter` (e.g. with `ToolVersionProbeFactory` and `ProviderCatalogFile`) actually correct?**
  _`AiToolAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `AntigravityAdapter`, `.files`, `ai/tool.py`, `ClaudeCodeAdapter`, `CodexAdapter`, `.headless_command`, `._paths_at`, `GeminiAdapter`, `Toolset`, `ProviderCatalogFile`, `RuleLayout`, `ToolVersionProbe`, `._derived_lack`, `.setting_for_reasoning`, `.instruction_files`, `CursorAdapter`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **Should `NotionAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07244843997884717 - nodes in this community are weakly interconnected._
- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `ProjectToolAdapter`, `._item_of`, `.__init__`, `._graphql`, `jira.py`, `._node`, `.file_issue`, `._obj`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.0807909604519774 - nodes in this community are weakly interconnected._