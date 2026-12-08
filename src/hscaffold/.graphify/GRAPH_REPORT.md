# Graph Report - hscaffold

## Corpus Check
- 480 files · ~119,525 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4010 nodes · 6556 edges · 429 communities (88 shown, 341 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 478 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- OverrideMerge
- AiToolScope
- HscaffoldCommand
- Template
- ChangePreview
- AiToolAdapter
- SEInvalidTopicQuestionException
- Doctor
- FragmentTopic
- ScopeRoots
- Manifest
- InterviewAnswer
- SEInvalidInterviewAnswerException
- PackOwnership
- Topic
- PythonPack
- RegistryKind
- AsyncRunnable
- HarnessConfigFile
- InterviewRecordFile
- LineKind
- ProjectFacts
- SkeletonFile
- InterviewRecord
- InterviewTopic
- SecretMask
- TemplateRenderer
- ManagedFile
- SEInvalidInterviewQuestionException
- Uninstall
- TypeScriptCodeItemScanner
- ProgressTracker
- TerminalConsole
- InterviewQuestion
- AnswerRecorder
- AgentOutputReader
- InterviewModel
- ToolchainCommand
- ExitCode
- HeadlessCommand
- TopicQuestion
- ScanFinding
- LanguagePack
- TypeScriptPack
- ModeProbe
- Prompt
- QuestionOption
- SEInvalidInterviewTopicException
- Diagnostic
- ManagedFileKind
- ScopeSpec
- ClaudeCodeAdapter
- FileKind
- enum
- SettingsFile
- GitConfig
- Lack
- AgentRequest
- SEInvalidModelException
- CoverageRow
- SEInvalidTopicException
- RegistryEntry
- GeminiAdapter
- SettingsMerge
- DriftFinding
- SEInvalidManagedFileException
- InterviewFile
- ToolFolder
- SEInvalidInterviewRecordException
- CodeItem
- PackDescription
- PackRule
- SEInvalidChangePreviewException
- RegistryContract
- LifecycleFlow
- EslintSettingReader
- SettingReader
- TypeScriptToolchain
- JsonEnvelopeReader
- ClaudeCodeOutputReader
- .uninstall
- Catalog
- OverrideReport
- UpgradeDiff
- Upgrade
- topics
- topics
- ConfirmPrompt
- TerminalView
- SEInvalidAgentRequestException
- adapter_errors.py
- FileSpec
- SEInvalidHarnessConfigException
- ModulesConfig
- CiStep
- SEInvalidManifestException
- SEInvalidRegistryEntryException
- lifecycle_errors.py
- setup/exceptions/interview_errors.py
- CodexOutputReader
- ToolAvailability
- PackRecognition
- TsconfigSettingReader
- LineWrapper
- AgentOutput
- hscaffold_exceptions
- runnable_factory.py
- DriftReport
- AdapterDescription
- TopicCondition
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- SEInvalidQuestionOptionException
- SEInvalidPackDescriptionException
- PackSetting
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SummaryTable
- ContentDigest
- OverrideFolder
- TopicOption
- CursorAdapter
- DoctorCommand
- SEHarnessFileError
- generation_errors.py
- SEManifestFileError
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidGitConfigException
- SEInvalidFragmentTopicException
- ScanMarker
- SEInvalidCiStepException
- SEInvalidCodeItemException
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidOverrideReportException
- DiagnosticPrinter
- PreviewScreen
- CatalogFile
- QuestionScreen
- registry_errors.py
- MultipleChoicePrompt
- AntigravityRuleCheck
- EntryPointScanner
- DriftCheck
- ProjectManagementConfig
- options
- PrettierSettingReader
- AntigravityAdapter
- templates
- CursorOutputReader
- templates
- templates
- SESettingsFileError
- SETemplateError
- SEInvalidAgentOutputException
- SEInvalidLackException
- SEInvalidProjectManagementConfigException
- SEInvalidCoverageException
- SEInvalidTopicOptionException
- SEInvalidScanFindingException
- SEInvalidScanMarkerException
- SEInvalidPackRuleException
- SEInvalidSkeletonFileException
- SEInvalidFileChangeException
- SEInvalidDriftFindingException
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidRegistryContractException
- QuestionSource
- ErrorReport
- terminal_errors.py
- ChoicePrompt
- TextPrompt
- ProjectConfig
- BackupFolder
- topics
- VersionFlag
- SETextFileError
- SEInvalidAiToolConfigException
- SEInvalidProjectConfigException
- SEInvalidFragmentException
- CostClass
- SEInvalidPackRecognitionException
- rows
- SEInvalidModulesConfigException
- markers

## God Nodes (most connected - your core abstractions)
1. `AiToolScope` - 63 edges
2. `AiToolAdapter` - 60 edges
3. `ExitCode` - 55 edges
4. `HarnessConfig` - 54 edges
5. `SEInvalidModelException` - 53 edges
6. `TerminalConsole` - 53 edges
7. `Manifest` - 43 edges
8. `InterviewRecord` - 37 edges
9. `TypeScriptPack` - 37 edges
10. `Uninstall` - 34 edges

## Surprising Connections (you probably didn't know these)
- `AgentOutputReader` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/agent_output.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `AgentTier`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/enums.py
- `AiToolAdapter` --uses--> `AgentTool`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/enums.py
- `AiToolAdapter` --uses--> `AgentOutput`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/outputs/output.py
- `AiToolAdapter` --uses--> `AgentRequest`  [INFERRED]
  adapters/ai/ai_tool.py → models/agent_runs/requests/request.py

## Import Cycles
- None detected.

## Communities (429 total, 341 thin omitted)

### Community 2 - "OverrideMerge"
Cohesion: 0.05
Nodes (6): SEOverrideError, SEOverrideInvalid, OverrideMerge, OverrideFormat, OverrideMode, Override

### Community 3 - "AiToolScope"
Cohesion: 0.06
Nodes (8): AiToolConfig, AiToolId, AiToolScope, HarnessConfig, Toolset, ScopeRender, Interview, InterviewSkillInstall

### Community 5 - "HscaffoldCommand"
Cohesion: 0.05
Nodes (4): HscaffoldCommand, InterviewCommand, UpgradeCommand, PackageVersion

### Community 6 - "Template"
Cohesion: 0.06
Nodes (3): GitIgnoreFile, TextFile, Template

### Community 7 - "ChangePreview"
Cohesion: 0.07
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 10 - "SEInvalidTopicQuestionException"
Cohesion: 0.07
Nodes (18): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException, SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy (+10 more)

### Community 11 - "Doctor"
Cohesion: 0.09
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Doctor

### Community 14 - "FragmentTopic"
Cohesion: 0.08
Nodes (3): Fragment, FragmentTopic, FragmentFile

### Community 18 - "SEInvalidInterviewAnswerException"
Cohesion: 0.09
Nodes (16): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy, SEInterviewAnswerInvalidQuestion (+8 more)

### Community 21 - "Topic"
Cohesion: 0.11
Nodes (4): PageKind, TopicGroup, TopicPart, Topic

### Community 24 - "AsyncRunnable"
Cohesion: 0.08
Nodes (3): AsyncRunnable, BaseRunnable, Runnable

### Community 27 - "LineKind"
Cohesion: 0.10
Nodes (3): LineKind, ThemeRole, Theme

### Community 34 - "ManagedFile"
Cohesion: 0.14
Nodes (3): Generation, ManagedFile, ManifestEntry

### Community 35 - "SEInvalidInterviewQuestionException"
Cohesion: 0.11
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 43 - "InterviewModel"
Cohesion: 0.09
Nodes (3): Coverage, InterviewModel, CoverageFile

### Community 45 - "ExitCode"
Cohesion: 0.13
Nodes (8): ExitCode, SEInterviewError, SEInterviewMarkersUnreadable, SEInterviewOptionUnknown, SEInterviewReasonMissing, SEInterviewRecordUnwritable, SEInterviewToolMissing, SEInterviewTopicUnknown

### Community 54 - "SEInvalidInterviewTopicException"
Cohesion: 0.14
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 59 - "FileKind"
Cohesion: 0.14
Nodes (3): CodexAdapter, AdapterCapability, FileKind

### Community 60 - "enum"
Cohesion: 0.11
Nodes (4): ProjectManagementTool, AnswerState, InterviewPart, TopicState

### Community 65 - "SEInvalidModelException"
Cohesion: 0.13
Nodes (6): SEError, SEException, SEInvalidModelException, SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 67 - "SEInvalidTopicException"
Cohesion: 0.15
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 69 - "GeminiAdapter"
Cohesion: 0.14
Nodes (3): GeminiAdapter, AgentTier, AgentTool

### Community 72 - "SEInvalidManagedFileException"
Cohesion: 0.15
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 75 - "SEInvalidInterviewRecordException"
Cohesion: 0.17
Nodes (8): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted, SEInterviewRecordInvalidStatus, SEInterviewRecordInvalidTopics, SEInvalidInterviewRecordException

### Community 79 - "SEInvalidChangePreviewException"
Cohesion: 0.17
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 85 - "JsonEnvelopeReader"
Cohesion: 0.15
Nodes (3): AntigravityOutputReader, GeminiOutputReader, JsonEnvelopeReader

### Community 92 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, condition, id, options, text, topics, becomes (+7 more)

### Community 93 - "topics"
Cohesion: 0.12
Nodes (15): label, recommended, id, options, text, topics, becomes, condition (+7 more)

### Community 97 - "SEInvalidAgentRequestException"
Cohesion: 0.19
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 98 - "adapter_errors.py"
Cohesion: 0.18
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 100 - "SEInvalidHarnessConfigException"
Cohesion: 0.19
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 103 - "SEInvalidManifestException"
Cohesion: 0.19
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 104 - "SEInvalidRegistryEntryException"
Cohesion: 0.19
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 105 - "lifecycle_errors.py"
Cohesion: 0.19
Nodes (7): SELifecycleAdapterInvalid, SELifecycleBackupFailed, SELifecycleConfigRefused, SELifecycleError, SELifecycleManifestUnreadable, SELifecyclePathOutsideScope, SELifecycleScopeMissing

### Community 106 - "setup/exceptions/interview_errors.py"
Cohesion: 0.19
Nodes (7): SEInterviewError, SEInterviewFileInvalid, SEInterviewFileMissing, SEInterviewFileUnparsable, SEInterviewFileUnreadable, SEInterviewFragmentRefused, SEInterviewVersionMismatch

### Community 113 - "hscaffold_exceptions"
Cohesion: 0.19
Nodes (5): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject, SEDriftReportInvalidFindings, SEInvalidDriftReportException

### Community 118 - "SEInvalidCatalogException"
Cohesion: 0.22
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 119 - "SEInvalidCoverageRowException"
Cohesion: 0.22
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 120 - "SEInvalidProjectFactsException"
Cohesion: 0.22
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 121 - "SEInvalidQuestionOptionException"
Cohesion: 0.22
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 122 - "SEInvalidPackDescriptionException"
Cohesion: 0.22
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 124 - "SEInvalidDoctorCheckException"
Cohesion: 0.22
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 125 - "SEInvalidDiagnosticException"
Cohesion: 0.22
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 134 - "SEHarnessFileError"
Cohesion: 0.25
Nodes (5): SEHarnessFileError, SEHarnessFileMissing, SEHarnessFileUnparsable, SEHarnessFileUnreadable, SEHarnessFileUnwritable

### Community 135 - "generation_errors.py"
Cohesion: 0.25
Nodes (5): SEGenerationError, SEGenerationFileUnwritable, SEGenerationPackClash, SEGenerationPackFolderClash, SEGenerationPackOutsideFolders

### Community 136 - "SEManifestFileError"
Cohesion: 0.25
Nodes (5): SEManifestFileError, SEManifestFileMissing, SEManifestFileUnparsable, SEManifestFileUnreadable, SEManifestFileUnwritable

### Community 137 - "SEInvalidToolAvailabilityException"
Cohesion: 0.25
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 138 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.25
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 139 - "SEInvalidHeadlessCommandException"
Cohesion: 0.25
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 140 - "SEInvalidScopeSpecException"
Cohesion: 0.25
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 141 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 142 - "SEInvalidFragmentTopicException"
Cohesion: 0.25
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 144 - "SEInvalidCiStepException"
Cohesion: 0.25
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 145 - "SEInvalidCodeItemException"
Cohesion: 0.25
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 146 - "language_pack_errors.py"
Cohesion: 0.24
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 147 - "SEInvalidPackSettingException"
Cohesion: 0.25
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 148 - "SEInvalidOverrideReportException"
Cohesion: 0.25
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 153 - "registry_errors.py"
Cohesion: 0.25
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 159 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 162 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 164 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 165 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 166 - "SESettingsFileError"
Cohesion: 0.31
Nodes (4): SESettingsFileError, SESettingsFileUnparsable, SESettingsFileUnreadable, SESettingsFileUnwritable

### Community 167 - "SETemplateError"
Cohesion: 0.31
Nodes (4): SETemplateError, SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing

### Community 168 - "SEInvalidAgentOutputException"
Cohesion: 0.31
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 169 - "SEInvalidLackException"
Cohesion: 0.31
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 170 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 171 - "SEInvalidCoverageException"
Cohesion: 0.31
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 172 - "SEInvalidTopicOptionException"
Cohesion: 0.31
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 173 - "SEInvalidScanFindingException"
Cohesion: 0.31
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 174 - "SEInvalidScanMarkerException"
Cohesion: 0.31
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 175 - "SEInvalidPackRuleException"
Cohesion: 0.31
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 176 - "SEInvalidSkeletonFileException"
Cohesion: 0.31
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 177 - "SEInvalidFileChangeException"
Cohesion: 0.31
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 178 - "SEInvalidDriftFindingException"
Cohesion: 0.31
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 179 - "SEInvalidOverrideException"
Cohesion: 0.31
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 180 - "SEInvalidRenderedFileException"
Cohesion: 0.31
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 181 - "SEInvalidTemplateException"
Cohesion: 0.31
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 182 - "SEInvalidRegistryContractException"
Cohesion: 0.31
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 185 - "terminal_errors.py"
Cohesion: 0.31
Nodes (4): SETerminalError, SETerminalNonInteractiveError, SETerminalProgressError, SETerminalUnknownIconError

### Community 191 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 194 - "SETextFileError"
Cohesion: 0.38
Nodes (3): SETextFileError, SETextFileUnreadable, SETextFileUnwritable

### Community 195 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 196 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

### Community 197 - "SEInvalidFragmentException"
Cohesion: 0.38
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 199 - "SEInvalidPackRecognitionException"
Cohesion: 0.38
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 200 - "rows"
Cohesion: 0.29
Nodes (6): checked-against, rows, covered-by, group, source, topic

### Community 205 - "markers"
Cohesion: 0.40
Nodes (4): markers, file, harness-key, value

## Knowledge Gaps
- **341 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ExitCode` connect `ExitCode` to `SEInvalidModelException`, `adapter_errors.py`, `AiToolScope`, `Uninstall`, `terminal_errors.py`, `generation_errors.py`, `lifecycle_errors.py`, `setup/exceptions/interview_errors.py`, `Doctor`, `ScopeRoots`, `language_pack_errors.py`, `DriftReport`, `Diagnostic`, `ErrorReport`, `registry_errors.py`, `Upgrade`, `enum`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `AiToolScope` (e.g. with `AiToolAdapter` and `AntigravityAdapter`) actually correct?**
  _`AiToolScope` has 26 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.04350205198358413 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidModelException` connect `SEInvalidModelException` to `SEInvalidToolAvailabilityException`, `SEInvalidAdapterDescriptionException`, `SEInvalidTopicQuestionException`, `SEInvalidHeadlessCommandException`, `SEInvalidScopeSpecException`, `SEInvalidFragmentTopicException`, `SEInvalidCiStepException`, `SEInvalidCodeItemException`, `SEInvalidInterviewAnswerException`, `SEInvalidPackSettingException`, `SEInvalidOverrideReportException`, `SEInvalidInterviewQuestionException`, `SEInvalidAgentOutputException`, `SEInvalidLackException`, `SEInvalidCoverageException`, `SEInvalidTopicOptionException`, `ExitCode`, `SEInvalidScanFindingException`, `SEInvalidScanMarkerException`, `SEInvalidPackRuleException`, `SEInvalidSkeletonFileException`, `SEInvalidFileChangeException`, `SEInvalidDriftFindingException`, `SEInvalidOverrideException`, `SEInvalidRenderedFileException`, `SEInvalidInterviewTopicException`, `SEInvalidTemplateException`, `SEInvalidRegistryContractException`, `SEInvalidTopicException`, `SEInvalidFragmentException`, `SEInvalidPackRecognitionException`, `SEInvalidManagedFileException`, `SEInvalidInterviewRecordException`, `SEInvalidChangePreviewException`, `SEInvalidAgentRequestException`, `SEInvalidHarnessConfigException`, `SEInvalidManifestException`, `SEInvalidRegistryEntryException`, `hscaffold_exceptions`, `SEInvalidCatalogException`, `SEInvalidCoverageRowException`, `SEInvalidProjectFactsException`, `SEInvalidQuestionOptionException`, `SEInvalidPackDescriptionException`, `SEInvalidDoctorCheckException`, `SEInvalidDiagnosticException`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.06564364876385337 - nodes in this community are weakly interconnected._
- **Why does `HarnessConfig` connect `AiToolScope` to `TemplateRenderer`, `ModulesConfig`, `CiStep`, `AiToolAdapter`, `Upgrade`, `Doctor`, `override_merge.py`, `LifecycleFlow`, `LanguagePack`, `TypeScriptPack`, `TypeScriptToolchain`, `PythonPack`, `GitConfig`, `ScopeSpec`, `ProjectManagementConfig`, `ProjectConfig`, `SkeletonFile`, `HarnessConfigFile`?**
  _High betweenness centrality (0.096) - this node is a cross-community bridge._
- **Should `OverrideMerge` be split into smaller, more focused modules?**
  _Cohesion score 0.05096153846153846 - nodes in this community are weakly interconnected._