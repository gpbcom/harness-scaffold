# Graph Report - models

## Corpus Check
- 141 files · ~17,859 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1025 nodes · 1356 edges · 128 communities (33 shown, 95 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 11 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- hscaffold_exceptions
- Diagnostic
- ChangePreview
- RegistryEntry
- enum
- AiToolScope
- ScopeSpec
- Manifest
- DriftFinding
- AgentRequest
- SEInvalidManagedFileException
- ManagedFile
- SEInvalidChangePreviewException
- Override
- SEInvalidAgentRequestException
- adapter_errors.py
- SEInvalidHarnessConfigException
- SEInvalidManifestException
- OverrideReport
- SEInvalidRegistryEntryException
- FileSpec
- ToolAvailability
- SEInvalidFileSpecException
- SEInvalidDiagnosticException
- HeadlessCommand
- RenderedFile
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidOverrideReportException
- Template
- AgentOutput
- SEInvalidGitConfigException
- SEInvalidAgentOutputException
- HarnessConfig
- ProjectManagementConfig
- SEInvalidFileChangeException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- HarnessSection
- SEInvalidProjectManagementConfigException
- AiToolConfig
- ProjectConfig
- SEInvalidAiToolConfigException
- hscaffold_models_config_harness_config_exceptions
- ModulesConfig
- SEInvalidProjectConfigException

## God Nodes (most connected - your core abstractions)
1. `ChangePreview` - 15 edges
2. `SEInvalidHarnessConfigException` - 14 edges
3. `HarnessConfig` - 12 edges
4. `Diagnostic` - 12 edges
5. `Manifest` - 12 edges
6. `AgentRequest` - 11 edges
7. `HarnessSection` - 11 edges
8. `FileChange` - 11 edges
9. `ManagedFile` - 11 edges
10. `DoctorCheck` - 10 edges

## Surprising Connections (you probably didn't know these)
- `HarnessConfig` --uses--> `AiToolConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/ai_tools/ai_tool_config.py
- `HarnessConfig` --uses--> `GitConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/git/git_config.py
- `HarnessConfig` --uses--> `ModulesConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/modules/modules_config.py
- `HarnessConfig` --uses--> `ProjectManagementConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/project_management/project_management_config.py
- `HarnessConfig` --uses--> `ProjectConfig`  [INFERRED]
  config/harness_config/harness_config.py → config/project/project_config.py

## Import Cycles
- None detected.

## Communities (128 total, 95 thin omitted)

### Community 0 - "hscaffold_exceptions"
Cohesion: 0.05
Nodes (19): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement, SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus (+11 more)

### Community 1 - "Diagnostic"
Cohesion: 0.07
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Diagnostic

### Community 2 - "ChangePreview"
Cohesion: 0.07
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 3 - "RegistryEntry"
Cohesion: 0.08
Nodes (3): RegistryContract, RegistryEntry, RegistryKind

### Community 4 - "enum"
Cohesion: 0.07
Nodes (5): GitHost, GitConfig, ProjectManagementTool, DriftState, ManagedFileKind

### Community 5 - "AiToolScope"
Cohesion: 0.09
Nodes (4): AdapterDescription, AiToolId, AiToolScope, ScopeRoots

### Community 6 - "ScopeSpec"
Cohesion: 0.08
Nodes (4): AdapterCapability, FileKind, Lack, ScopeSpec

### Community 9 - "AgentRequest"
Cohesion: 0.14
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 10 - "SEInvalidManagedFileException"
Cohesion: 0.13
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 12 - "SEInvalidChangePreviewException"
Cohesion: 0.16
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 13 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 14 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 15 - "adapter_errors.py"
Cohesion: 0.17
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 16 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 17 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 19 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 22 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 23 - "SEInvalidDiagnosticException"
Cohesion: 0.20
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 27 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 28 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 29 - "SEInvalidHeadlessCommandException"
Cohesion: 0.23
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 30 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 33 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 37 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 38 - "SEInvalidAgentOutputException"
Cohesion: 0.27
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 42 - "SEInvalidFileChangeException"
Cohesion: 0.27
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 43 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 44 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 45 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 46 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 48 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 53 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 56 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **95 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ChangePreview` connect `ChangePreview` to `preview.py`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Should `hscaffold_exceptions` be split into smaller, more focused modules?**
  _Cohesion score 0.05272108843537415 - nodes in this community are weakly interconnected._
- **Why does `DriftFinding` connect `DriftFinding` to `typing`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `Diagnostic` be split into smaller, more focused modules?**
  _Cohesion score 0.06765327695560254 - nodes in this community are weakly interconnected._
- **Why does `ManagedFile` connect `ManagedFile` to `preview.py`, `Manifest`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Should `ChangePreview` be split into smaller, more focused modules?**
  _Cohesion score 0.06866002214839424 - nodes in this community are weakly interconnected._
- **Should `RegistryEntry` be split into smaller, more focused modules?**
  _Cohesion score 0.08408408408408409 - nodes in this community are weakly interconnected._