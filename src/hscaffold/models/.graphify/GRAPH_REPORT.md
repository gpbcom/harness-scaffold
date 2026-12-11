# Graph Report - models

## Corpus Check
- 374 files · ~53,865 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2974 nodes · 4026 edges · 363 communities (95 shown, 268 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 49 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RelativePath
- SafetyScanFinding
- InterviewQuestion
- SetupSummary
- ManagedFile
- Diagnostic
- ChangePreview
- InterviewAnswer
- RegistryEntry
- GitAccount
- SEInvalidInterviewAnswerException
- DriftFinding
- SEInvalidInterviewQuestionException
- Manifest
- SEInvalidInterviewRecordException
- PullRequest
- TopicQuestion
- Topic
- PlanTask
- SEInvalidPullRequestException
- InterviewRecord
- SEInvalidInterviewTopicException
- SEInvalidPlanTaskException
- HarnessConfig
- SetupStep
- GitConfig
- SEInvalidTopicException
- ToolchainCommand
- SEInvalidSetupStepException
- Catalog
- CoverageRow
- SEInvalidManagedFileException
- SEGitHostError
- SEInvalidChangePreviewException
- Override
- SetupState
- AgentRequest
- BranchProtection
- CheckResult
- InterviewTopic
- PackOwnership
- SEInvalidAgentRequestException
- adapter_errors.py
- SEInvalidHarnessConfigException
- LanguageConfig
- SEInvalidBranchProtectionException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- OverrideReport
- SEInvalidRegistryEntryException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- FileSpec
- PackDescription
- ToolAvailability
- SEInvalidFileSpecException
- ScopeSpec
- CheckRun
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- ProjectFacts
- SEInvalidQuestionOptionException
- SEInvalidPackDescriptionException
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SEInvalidSafetyScanFindingException
- LanguageChoice
- AdapterDescription
- HeadlessCommand
- Degradation
- git_adapters/enums.py
- WorkflowRun
- RenderedFile
- InterviewModel
- FragmentTopic
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- SEInvalidCheckRunException
- SEInvalidDegradationException
- SEInvalidWorkflowRunException
- SEInvalidFragmentTopicException
- TopicOption
- SEInvalidCiStepException
- SEInvalidCodeItemException
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- ScopeRoots
- SEInvalidOverrideReportException
- SEInvalidSafetyScanPatternException
- Template
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- AgentOutput
- Lack
- SEInvalidGitConfigException
- enum
- FixedCommandResult
- GitHostDescription
- Coverage
- TopicCondition
- ScanFinding
- ScanMarker
- PackRule
- WizardAnswers
- SEInvalidAgentOutputException
- SEInvalidLackException
- ProjectManagementConfig
- SEInvalidFixedCommandResultException
- SEInvalidGitAccessException
- SEInvalidGitAccountException
- SEInvalidGitHostDescriptionException
- SEInvalidPipelineFileException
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
- SEInvalidLanguageChoiceException
- SEInvalidSummaryClashException
- SEInvalidWizardAnswersException
- HarnessSection
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
- GitBranch
- GitIssue
- PageKind
- SetupStepState
- summaries/enums.py
- AiToolConfig
- ProjectConfig
- SEInvalidApprovalException
- SEInvalidGitBranchException
- SEInvalidGitIssueException
- SEInvalidFragmentException
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- SEInvalidPackOwnershipException
- SEInvalidSafetyScanQuestionException
- AgentTier
- AdapterCapability
- AiToolScope
- SEInvalidAiToolConfigException
- hscaffold_models_config_harness_config_exceptions
- ModulesConfig
- SEInvalidProjectConfigException
- FixedCommandStatus
- hscaffold_exceptions
- InterviewPart
- RecordStatus
- AgentRole
- CheckStatus

## God Nodes (most connected - your core abstractions)
1. `SetupStep` - 26 edges
2. `InterviewAnswer` - 21 edges
3. `InterviewRecord` - 21 edges
4. `Topic` - 19 edges
5. `SEInvalidInterviewAnswerException` - 19 edges
6. `HarnessConfig` - 17 edges
7. `TopicQuestion` - 17 edges
8. `InterviewQuestion` - 16 edges
9. `InterviewTopic` - 16 edges
10. `SEInvalidHarnessConfigException` - 15 edges

## Surprising Connections (you probably didn't know these)
- `WizardAnswers` --uses--> `AiToolConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/ai_tools/ai_tool_config.py
- `WizardAnswers` --uses--> `GitConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/git/git_config.py
- `WizardAnswers` --uses--> `ModulesConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/modules/modules_config.py
- `WizardAnswers` --uses--> `ProjectConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/project/project_config.py
- `WizardAnswers` --uses--> `ProjectManagementConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/project_management/project_management_config.py

## Import Cycles
- None detected.

## Communities (363 total, 268 thin omitted)

### Community 0 - "RelativePath"
Cohesion: 0.05
Nodes (5): CiStep, CodeItem, PackRecognition, RelativePath, PackSetting

### Community 1 - "SafetyScanFinding"
Cohesion: 0.06
Nodes (5): SafetyScanAnswer, SafetyScanKind, SafetyScanFinding, SafetyScanPattern, SafetyScanQuestion

### Community 3 - "SetupSummary"
Cohesion: 0.06
Nodes (3): SummaryClash, SummaryFileGroup, SetupSummary

### Community 4 - "ManagedFile"
Cohesion: 0.07
Nodes (4): PipelineFile, SkeletonFile, ManagedFileKind, ManagedFile

### Community 5 - "Diagnostic"
Cohesion: 0.06
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Diagnostic

### Community 6 - "ChangePreview"
Cohesion: 0.07
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 8 - "RegistryEntry"
Cohesion: 0.08
Nodes (3): RegistryContract, RegistryEntry, RegistryKind

### Community 9 - "GitAccount"
Cohesion: 0.08
Nodes (3): GitAccess, GitAccount, Approval

### Community 10 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 11 - "DriftFinding"
Cohesion: 0.09
Nodes (3): DriftFinding, DriftState, DriftReport

### Community 12 - "SEInvalidInterviewQuestionException"
Cohesion: 0.10
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 17 - "SEInvalidInterviewRecordException"
Cohesion: 0.12
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 23 - "SEInvalidPullRequestException"
Cohesion: 0.13
Nodes (10): SEInvalidPullRequestException, SEPullRequestInvalidAddress, SEPullRequestInvalidApprovals, SEPullRequestInvalidBase, SEPullRequestInvalidChecks, SEPullRequestInvalidDraft, SEPullRequestInvalidHead, SEPullRequestInvalidLabels (+2 more)

### Community 25 - "SEInvalidInterviewTopicException"
Cohesion: 0.13
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 26 - "SEInvalidPlanTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 30 - "SEInvalidTopicException"
Cohesion: 0.14
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 31 - "ToolchainCommand"
Cohesion: 0.14
Nodes (3): CodeItemKind, CostClass, ToolchainCommand

### Community 32 - "SEInvalidSetupStepException"
Cohesion: 0.14
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 36 - "SEInvalidManagedFileException"
Cohesion: 0.14
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 37 - "SEGitHostError"
Cohesion: 0.15
Nodes (7): SEGitHostError, SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError, SEGitHostUnreachableError

### Community 38 - "SEInvalidChangePreviewException"
Cohesion: 0.16
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 39 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 47 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 48 - "adapter_errors.py"
Cohesion: 0.17
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 50 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 52 - "SEInvalidBranchProtectionException"
Cohesion: 0.17
Nodes (7): SEBranchProtectionInvalidBranch, SEBranchProtectionInvalidForcePushAllowed, SEBranchProtectionInvalidNotes, SEBranchProtectionInvalidRequiredApprovals, SEBranchProtectionInvalidRequiredChecks, SEBranchProtectionInvalidSignedCommits, SEInvalidBranchProtectionException

### Community 53 - "SEInvalidTopicQuestionException"
Cohesion: 0.17
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 54 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 56 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 57 - "SEInvalidSetupStateException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 58 - "SEInvalidSetupSummaryException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 63 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 67 - "SEInvalidCatalogException"
Cohesion: 0.20
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 68 - "SEInvalidCoverageRowException"
Cohesion: 0.20
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 69 - "SEInvalidProjectFactsException"
Cohesion: 0.20
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 71 - "SEInvalidQuestionOptionException"
Cohesion: 0.20
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 72 - "SEInvalidPackDescriptionException"
Cohesion: 0.20
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 73 - "SEInvalidDoctorCheckException"
Cohesion: 0.20
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 74 - "SEInvalidDiagnosticException"
Cohesion: 0.20
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 75 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 81 - "git_adapters/enums.py"
Cohesion: 0.26
Nodes (5): CheckState, GitAccountKind, GitCaller, GitHostCapability, PullRequestState

### Community 87 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 88 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 89 - "SEInvalidHeadlessCommandException"
Cohesion: 0.23
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 90 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 91 - "SEInvalidCheckRunException"
Cohesion: 0.23
Nodes (5): SECheckRunInvalidAddress, SECheckRunInvalidName, SECheckRunInvalidRunAt, SECheckRunInvalidState, SEInvalidCheckRunException

### Community 92 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidInstead, SEDegradationInvalidOff, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 93 - "SEInvalidWorkflowRunException"
Cohesion: 0.23
Nodes (5): SEInvalidWorkflowRunException, SEWorkflowRunInvalidAddress, SEWorkflowRunInvalidId, SEWorkflowRunInvalidState, SEWorkflowRunInvalidWorkflow

### Community 95 - "SEInvalidFragmentTopicException"
Cohesion: 0.23
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 97 - "SEInvalidCiStepException"
Cohesion: 0.23
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 98 - "SEInvalidCodeItemException"
Cohesion: 0.23
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 99 - "language_pack_errors.py"
Cohesion: 0.21
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 100 - "SEInvalidPackSettingException"
Cohesion: 0.23
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 101 - "SEInvalidToolchainCommandException"
Cohesion: 0.23
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 103 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 104 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 106 - "SEInvalidCheckResultException"
Cohesion: 0.23
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 107 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.23
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 110 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 120 - "SEInvalidAgentOutputException"
Cohesion: 0.27
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 121 - "SEInvalidLackException"
Cohesion: 0.27
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 124 - "SEInvalidFixedCommandResultException"
Cohesion: 0.27
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 125 - "SEInvalidGitAccessException"
Cohesion: 0.27
Nodes (4): SEGitAccessInvalidAccount, SEGitAccessInvalidNeededScopes, SEGitAccessInvalidScopes, SEInvalidGitAccessException

### Community 126 - "SEInvalidGitAccountException"
Cohesion: 0.27
Nodes (4): SEGitAccountInvalidDisplayName, SEGitAccountInvalidKind, SEGitAccountInvalidLogin, SEInvalidGitAccountException

### Community 127 - "SEInvalidGitHostDescriptionException"
Cohesion: 0.27
Nodes (4): SEGitHostDescriptionInvalidCapabilities, SEGitHostDescriptionInvalidId, SEGitHostDescriptionInvalidInterfaceVersion, SEInvalidGitHostDescriptionException

### Community 128 - "SEInvalidPipelineFileException"
Cohesion: 0.27
Nodes (4): SEInvalidPipelineFileException, SEPipelineFileInvalidKind, SEPipelineFileInvalidPath, SEPipelineFileInvalidTemplate

### Community 129 - "SEInvalidCoverageException"
Cohesion: 0.27
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 130 - "SEInvalidTopicOptionException"
Cohesion: 0.27
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 131 - "SEInvalidScanFindingException"
Cohesion: 0.27
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 132 - "SEInvalidScanMarkerException"
Cohesion: 0.27
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 133 - "SEInvalidPackRuleException"
Cohesion: 0.27
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 134 - "SEInvalidSkeletonFileException"
Cohesion: 0.27
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 135 - "SEInvalidFileChangeException"
Cohesion: 0.27
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 136 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 137 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 138 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 139 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 140 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 141 - "SEInvalidLanguageChoiceException"
Cohesion: 0.27
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 142 - "SEInvalidSummaryClashException"
Cohesion: 0.27
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 143 - "SEInvalidWizardAnswersException"
Cohesion: 0.27
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 145 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 146 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 149 - "PageKind"
Cohesion: 0.33
Nodes (3): PageKind, TopicGroup, TopicPart

### Community 151 - "summaries/enums.py"
Cohesion: 0.33
Nodes (3): SummaryChoice, SummaryGroupKind, SummaryStep

### Community 154 - "SEInvalidApprovalException"
Cohesion: 0.32
Nodes (3): SEApprovalInvalidAccount, SEApprovalInvalidApprovedAt, SEInvalidApprovalException

### Community 155 - "SEInvalidGitBranchException"
Cohesion: 0.32
Nodes (3): SEGitBranchInvalidCommit, SEGitBranchInvalidName, SEInvalidGitBranchException

### Community 156 - "SEInvalidGitIssueException"
Cohesion: 0.32
Nodes (3): SEGitIssueInvalidAddress, SEGitIssueInvalidNumber, SEInvalidGitIssueException

### Community 157 - "SEInvalidFragmentException"
Cohesion: 0.32
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 158 - "SEInvalidPackRecognitionException"
Cohesion: 0.32
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 159 - "SEInvalidScopeRootsException"
Cohesion: 0.32
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 160 - "SEInvalidPackOwnershipException"
Cohesion: 0.32
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 161 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

### Community 166 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 169 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **268 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TopicQuestion` connect `TopicQuestion` to `TopicOption`, `hscaffold_models_interview_interview_model`, `TopicCondition`, `InterviewModel`, `FragmentTopic`, `Topic`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `RelativePath` be split into smaller, more focused modules?**
  _Cohesion score 0.05224963715529753 - nodes in this community are weakly interconnected._
- **Why does `Coverage` connect `Coverage` to `CoverageRow`, `InterviewModel`, `hscaffold_models_interview_interview_model`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `SafetyScanFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `InterviewAnswer` connect `InterviewAnswer` to `InterviewRecord`, `record.py`, `InterviewTopic`, `.is_confirmable`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `InterviewQuestion` be split into smaller, more focused modules?**
  _Cohesion score 0.0666049953746531 - nodes in this community are weakly interconnected._
- **Should `SetupSummary` be split into smaller, more focused modules?**
  _Cohesion score 0.06105457909343201 - nodes in this community are weakly interconnected._