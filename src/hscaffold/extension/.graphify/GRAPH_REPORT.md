# Graph Report - extension

## Corpus Check
- 179 files · ~99,085 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3253 nodes · 5794 edges · 298 communities (20 shown, 278 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NotionReader
- GitHubAnswer
- TrelloReader
- NoToolAdapter
- JiraReader
- GitLabReader
- Registry
- LanguagePack
- PlainRepository
- catalog_errors.py
- JsonEnvelopeReader
- ClaudeCodeAdapter
- LinearIssueReader
- HttpClient
- ShortcutStoryReader
- TypeScriptCodeItemScanner
- ToolVersionProbe
- GitHubProjectAdapter
- NotionAdapter
- PackRepository
- GitLabApi
- AdapterLookup
- SEPackSourceError
- AiToolAdapter
- TrelloAdapter
- PackStore
- BitbucketReader
- GitHubApiClient
- NotionClient
- PackSource
- hscaffold_extension_adapter_ai_layout
- BitbucketApi
- CodexAdapter
- GitHubClient
- GitHostClient
- ProviderCatalogFile
- RuleLayout
- anthropic.yaml
- google.yaml
- openai.yaml
- EslintSettingReader
- TypeScriptPack
- CursorAdapter
- bug-report.yml
- feature-request.yml
- GitHostAdapter
- ClaudeCodeOutputReader
- PlainGitAdapter
- TypeScriptToolchain
- PackManifestFile
- GeminiAdapter
- TsconfigSettingReader
- PackLockFile
- CodexOutputReader
- AgentOutputReader
- BitbucketAdapter
- GitHubAdapter
- JiraAdapter
- ProjectToolAdapter
- LinearGraphqlClient
- LinearAdapter
- models
- checks
- checks
- TypeScriptSkeleton
- ShortcutAdapter
- ShortcutRestClient
- PrettierSettingReader
- SettingReader
- AntigravityRuleCheck
- GitLabAdapter
- JiraClient
- PackRuleCatalog
- options
- templates
- CursorOutputReader
- templates
- templates
- PythonPack
- topics
- rules
- rules
- ProjectToolClient
- vendor.yaml

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 56 edges
2. `AiToolAdapter` - 53 edges
3. `GitHostAdapter` - 53 edges
4. `ShortcutAdapter` - 51 edges
5. `JiraAdapter` - 42 edges
6. `LinearAdapter` - 42 edges
7. `NotionAdapter` - 42 edges
8. `TrelloAdapter` - 41 edges
9. `GitHubAdapter` - 39 edges
10. `GitLabAdapter` - 38 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `ProviderCatalogFile`  [INFERRED]
  adapter/ai/tool.py → catalog/provider/provider.py
- `AdapterLookup` --uses--> `Registry`  [INFERRED]
  adapter/lookup/lookup.py → registry/registry.py
- `ClaudeCodeAdapter` --uses--> `ClaudeCodeRuleLayout`  [INFERRED]
  adapter/ai/claude/claude.py → adapter/ai/claude/rule/layout.py
- `AiToolAdapter` --uses--> `ToolVersionProbeFactory`  [INFERRED]
  adapter/ai/tool.py → adapter/ai/version/factory/factory.py
- `AdapterLookup` --uses--> `AiToolAdapter`  [INFERRED]
  adapter/lookup/lookup.py → adapter/ai/tool.py

## Import Cycles
- None detected.

## Communities (298 total, 278 thin omitted)

### Community 14 - "catalog_errors.py"
Cohesion: 0.08
Nodes (12): SELookupAdapterInvalidError, SELookupError, SECatalogError, SECatalogInvalid, SECatalogMissing, SECatalogUnparsable, SECatalogUnreadable, SERegistryContractError (+4 more)

### Community 15 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, JsonEnvelopeReader, GeminiOutputReader

### Community 30 - "SEPackSourceError"
Cohesion: 0.12
Nodes (11): SEPackSourceCredentialError, SEPackSourceEngineRangeError, SEPackSourceError, SEPackSourceLockError, SEPackSourceManifestError, SEPackSourceNotNeutralError, SEPackSourceReadError, SEPackSourceSignatureError (+3 more)

### Community 40 - "hscaffold_extension_adapter_ai_layout"
Cohesion: 0.10
Nodes (4): ClaudeCodeRuleLayout, CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 55 - "anthropic.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 56 - "google.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 57 - "openai.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 61 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 62 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 98 - "models"
Cohesion: 0.15
Nodes (12): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, tiers (+4 more)

### Community 99 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 100 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 130 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 131 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 133 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 134 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 155 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 191 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

### Community 192 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

### Community 203 - "vendor.yaml"
Cohesion: 0.50
Nodes (3): models, providers, tools

## Knowledge Gaps
- **278 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `LinearAdapter`, `TrelloAdapter`, `NoToolAdapter`, `.file_issue`, `.link`, `jira.py`, `BoardItem`, `Degradation`, `ShortcutAdapter`, `.create_item`, `GitHubProjectAdapter`, `._error`, `NotionAdapter`, `JiraAdapter`, `AdapterLookup`, `.assign`, `.__init__`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `AiToolAdapter` (e.g. with `ToolVersionProbeFactory` and `ProviderCatalogFile`) actually correct?**
  _`AiToolAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `NotionReader` be split into smaller, more focused modules?**
  _Cohesion score 0.05487269534679543 - nodes in this community are weakly interconnected._
- **Why does `GitHostAdapter` connect `GitHostAdapter` to `.start_workflow`, `.set_branch_protection`, `PlainGitAdapter`, `.check_caller`, `gitlab.py`, `.pipeline_files`, `._push_with_git`, `.create_issue`, `Degradation`, `.push_branch`, `BitbucketAdapter`, `GitHubAdapter`, `.merge_pull_request`, `.current_account`, `.__init__`, `GitLabAdapter`, `AdapterLookup`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `._paths_at`, `ai/tool.py`, `GeminiAdapter`, `.files`, `CodexAdapter`, `.describe`, `.headless_command`, `AdapterLookup`, `JsonEnvelopeReader`, `ClaudeCodeAdapter`, `RuleLayout`, `._derived_lack`, `.setting_for_reasoning`, `ProviderCatalogFile`, `ToolVersionProbe`, `CursorAdapter`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Should `TrelloReader` be split into smaller, more focused modules?**
  _Cohesion score 0.05136612021857923 - nodes in this community are weakly interconnected._