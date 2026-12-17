# Graph Report - extension

## Corpus Check
- 205 files · ~104,676 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3493 nodes · 6247 edges · 308 communities (20 shown, 288 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 49 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- GitHubAnswer
- NotionAdapter
- NoToolAdapter
- SEPackSourceError
- GitHubApiClient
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
- JsonEnvelopeReader
- ClaudeCodeAdapter
- LinearIssueReader
- NotionDatabase
- ShortcutStoryReader
- ToolVersionProbe
- GitHubProjectAdapter
- TrelloBoard
- TypeScriptCodeItemScanner
- LinearGraphqlClient
- Registry
- BitbucketStatuses
- JiraClient
- TypeScriptPack
- hscaffold_extension_adapter_ai_layout
- CodexAdapter
- PipelineJobReader
- LinearAdapter
- ShortcutRestClient
- ProviderCatalogFile
- TypeScriptToolchain
- PackSource
- RuleLayout
- AiToolAdapter
- anthropic.yaml
- google.yaml
- openai.yaml
- EslintSettingReader
- CursorAdapter
- bug-report.yml
- feature-request.yml
- CardDescription
- PackRepository
- ClaudeCodeOutputReader
- BitbucketAccounts
- GitHostAdapter
- PlainGitAdapter
- Toolset
- EntryPointScanner
- GeminiAdapter
- BitbucketRestrictions
- TsconfigSettingReader
- PackLockFile
- CodexOutputReader
- BitbucketAdapter
- BranchPush
- TransitionWalk
- ProjectToolAdapter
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
- AgentOutputReader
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
- `ClaudeCodeAdapter` --uses--> `ClaudeCodeRuleLayout`  [INFERRED]
  adapter/ai/claude/claude.py → adapter/ai/claude/rule/layout.py

## Import Cycles
- None detected.

## Communities (308 total, 288 thin omitted)

### Community 4 - "SEPackSourceError"
Cohesion: 0.06
Nodes (21): SECatalogError, SECatalogInvalid, SECatalogMissing, SECatalogUnparsable, SECatalogUnreadable, SERegistryContractError, SERegistryDuplicateNameError, SERegistryError (+13 more)

### Community 12 - "PackStore"
Cohesion: 0.07
Nodes (3): NeutralityCheck, ContentDigest, PackStore

### Community 22 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, JsonEnvelopeReader, GeminiOutputReader

### Community 44 - "hscaffold_extension_adapter_ai_layout"
Cohesion: 0.10
Nodes (4): ClaudeCodeRuleLayout, CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 57 - "anthropic.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 58 - "google.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 59 - "openai.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 63 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 64 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 102 - "models"
Cohesion: 0.15
Nodes (12): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, tiers (+4 more)

### Community 103 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 105 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 137 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 138 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 140 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 141 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 163 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 197 - "rules"
Cohesion: 0.40
Nodes (4): rules, family, name, statement

### Community 198 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

### Community 203 - "vendor.yaml"
Cohesion: 0.50
Nodes (3): models, providers, tools

## Knowledge Gaps
- **288 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GitHostAdapter` connect `GitHostAdapter` to `.__init__`, `Degradation`, `gitlab.py`, `.push_branch`, `.set_branch_protection`, `PlainGitAdapter`, `.delete_branch`, `HostResolver`, `.check_access`, `GitHubAdapter`, `.create_issue`, `.start_workflow`, `.pipeline_files`, `GitLabAdapter`, `BitbucketAdapter`, `.merge_pull_request`, `.current_account`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `AiToolAdapter` (e.g. with `ToolVersionProbeFactory` and `ProviderCatalogFile`) actually correct?**
  _`AiToolAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `.files`, `Toolset`, `CodexAdapter`, `ai/tool.py`, `GeminiAdapter`, `._paths_at`, `.headless_command`, `ProviderCatalogFile`, `.instruction_files`, `RuleLayout`, `JsonEnvelopeReader`, `ClaudeCodeAdapter`, `._derived_lack`, `.setting_for_reasoning`, `ToolVersionProbe`, `CursorAdapter`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.07826546800634585 - nodes in this community are weakly interconnected._
- **Why does `GitHubProjectAdapter` connect `GitHubProjectAdapter` to `ProjectToolAdapter`, `._item_of`, `pydantic`, `.__init__`, `._graphql`, `.file_issue`, `._obj`, `._node`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Should `NotionAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.07244843997884717 - nodes in this community are weakly interconnected._