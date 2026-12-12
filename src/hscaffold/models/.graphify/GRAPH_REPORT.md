# Graph Report - models

## Corpus Check
- 427 files · ~63,068 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3429 nodes · 4646 edges · 416 communities (109 shown, 307 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 52 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- RelativePath
- SafetyScanFinding
- InterviewQuestion
- Manifest
- SetupSummary
- Diagnostic
- ChangePreview
- InterviewAnswer
- RegistryEntry
- SEInvalidInterviewAnswerException
- CoverageRow
- DriftFinding
- SEInvalidInterviewQuestionException
- SkeletonFile
- AgentRequest
- SEInvalidInterviewRecordException
- HarnessConfig
- PullRequest
- TopicQuestion
- Topic
- PlanTask
- RuleEntry
- SEInvalidPullRequestException
- InterviewRecord
- SEInvalidInterviewTopicException
- IntegrationResult
- SEInvalidPlanTaskException
- SetupStep
- SEInvalidTopicException
- ToolchainCommand
- SEInvalidHandoffException
- SEInvalidSetupStepException
- WizardAnswers
- Catalog
- SEInvalidManagedFileException
- Handoff
- RuleReport
- FixedCommandResult
- SEGitHostError
- SEInvalidChangePreviewException
- Override
- SEInvalidIntegrationResultException
- SetupState
- BranchProtection
- CheckResult
- InterviewTopic
- PackOwnership
- RuleFinding
- RulePage
- SEInvalidAgentRequestException
- adapter_errors.py
- SEInvalidHarnessConfigException
- LanguageConfig
- enum
- SEInvalidBranchProtectionException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- OverrideReport
- Worktree
- SEInvalidRegistryEntryException
- SEInvalidRuleReportException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- FileSpec
- GitConfig
- PackDescription
- EnforcementRegistry
- ToolAvailability
- SEInvalidFileSpecException
- ScopeSpec
- RulesConfig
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
- SEInvalidWorktreeException
- SEInvalidRuleEntryException
- SEInvalidRuleFindingException
- SEInvalidRulePageException
- LanguageChoice
- AdapterDescription
- HeadlessCommand
- SEInvalidRulesConfigException
- GitAccess
- Degradation
- git_adapters/enums.py
- WorkflowRun
- hscaffold_exceptions
- RenderedFile
- InterviewModel
- FragmentTopic
- GapChange
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- Approval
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
- GitRefusal
- SEInvalidGapChangeException
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- AgentOutput
- Lack
- SEInvalidGitConfigException
- GitAccount
- GitHostDescription
- TopicCondition
- ScanFinding
- ScanMarker
- PackRule
- Enforcer
- EnforcerKind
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
- SEInvalidGitRefusalException
- SEInvalidRegistryContractException
- SEInvalidEnforcerException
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
- ProjectConfig
- SEInvalidApprovalException
- SEInvalidGitBranchException
- SEInvalidGitIssueException
- SEInvalidFragmentException
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- SEInvalidPackOwnershipException
- SEInvalidSafetyScanQuestionException
- AdapterCapability
- AiToolScope
- SEInvalidAiToolConfigException
- hscaffold_models_config_harness_config_exceptions
- ModulesConfig
- SEInvalidProjectConfigException
- InterviewPart
- GitHost
- RecordStatus
- HandoffStatus
- AgentRole
- CheckStatus

## God Nodes (most connected - your core abstractions)
1. `SetupStep` - 26 edges
2. `InterviewAnswer` - 21 edges
3. `InterviewRecord` - 21 edges
4. `HarnessConfig` - 19 edges
5. `Topic` - 19 edges
6. `SEInvalidInterviewAnswerException` - 19 edges
7. `TopicQuestion` - 17 edges
8. `SEInvalidHarnessConfigException` - 16 edges
9. `InterviewQuestion` - 16 edges
10. `InterviewTopic` - 16 edges

## Surprising Connections (you probably didn't know these)
- `WizardAnswers` --uses--> `GitConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/git/git_config.py
- `WizardAnswers` --uses--> `ModulesConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/modules/modules_config.py
- `WizardAnswers` --uses--> `ProjectConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/project/project_config.py
- `WizardAnswers` --uses--> `ProjectManagementConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/project_management/project_management_config.py
- `WizardAnswers` --uses--> `AiToolConfig`  [INFERRED]
  setup/wizard_answers/wizard_answers.py → config/ai_tools/ai_tool_config.py

## Import Cycles
- None detected.

## Communities (416 total, 307 thin omitted)

### Community 0 - "RelativePath"
Cohesion: 0.05
Nodes (5): CiStep, CodeItem, PackRecognition, RelativePath, PackSetting

### Community 1 - "SafetyScanFinding"
Cohesion: 0.06
Nodes (5): SafetyScanAnswer, SafetyScanKind, SafetyScanFinding, SafetyScanPattern, SafetyScanQuestion

### Community 3 - "Manifest"
Cohesion: 0.07
Nodes (3): ManagedFile, ManifestEntry, Manifest

### Community 4 - "SetupSummary"
Cohesion: 0.06
Nodes (3): SummaryClash, SummaryFileGroup, SetupSummary

### Community 5 - "Diagnostic"
Cohesion: 0.06
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Diagnostic

### Community 6 - "ChangePreview"
Cohesion: 0.07
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 8 - "RegistryEntry"
Cohesion: 0.08
Nodes (3): RegistryContract, RegistryEntry, RegistryKind

### Community 9 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 11 - "DriftFinding"
Cohesion: 0.09
Nodes (3): DriftFinding, DriftState, DriftReport

### Community 12 - "SEInvalidInterviewQuestionException"
Cohesion: 0.10
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 13 - "SkeletonFile"
Cohesion: 0.10
Nodes (3): PipelineFile, SkeletonFile, ManagedFileKind

### Community 17 - "AgentRequest"
Cohesion: 0.14
Nodes (3): AgentTier, AgentTool, AgentRequest

### Community 19 - "SEInvalidInterviewRecordException"
Cohesion: 0.12
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 26 - "SEInvalidPullRequestException"
Cohesion: 0.13
Nodes (10): SEInvalidPullRequestException, SEPullRequestInvalidAddress, SEPullRequestInvalidApprovals, SEPullRequestInvalidBase, SEPullRequestInvalidChecks, SEPullRequestInvalidDraft, SEPullRequestInvalidHead, SEPullRequestInvalidLabels (+2 more)

### Community 28 - "SEInvalidInterviewTopicException"
Cohesion: 0.13
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 30 - "SEInvalidPlanTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 33 - "SEInvalidTopicException"
Cohesion: 0.14
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 34 - "ToolchainCommand"
Cohesion: 0.14
Nodes (3): CodeItemKind, CostClass, ToolchainCommand

### Community 35 - "SEInvalidHandoffException"
Cohesion: 0.14
Nodes (9): SEHandoffBlockedWithoutBlockers, SEHandoffInvalidAssumptions, SEHandoffInvalidBaseTree, SEHandoffInvalidBlockedBy, SEHandoffInvalidFiles, SEHandoffInvalidPatch, SEHandoffInvalidStatus, SEHandoffInvalidTask (+1 more)

### Community 36 - "SEInvalidSetupStepException"
Cohesion: 0.14
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 40 - "SEInvalidManagedFileException"
Cohesion: 0.14
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 44 - "SEGitHostError"
Cohesion: 0.15
Nodes (7): SEGitHostError, SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError, SEGitHostUnreachableError

### Community 45 - "SEInvalidChangePreviewException"
Cohesion: 0.16
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 46 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 47 - "SEInvalidIntegrationResultException"
Cohesion: 0.16
Nodes (8): SEIntegrationResultConflictWithoutTask, SEIntegrationResultInvalidAppended, SEIntegrationResultInvalidConflictOwners, SEIntegrationResultInvalidConflictTask, SEIntegrationResultInvalidIntegrated, SEIntegrationResultInvalidPending, SEIntegrationResultInvalidRefused, SEInvalidIntegrationResultException

### Community 56 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 57 - "adapter_errors.py"
Cohesion: 0.17
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 59 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 61 - "enum"
Cohesion: 0.12
Nodes (3): ProjectManagementTool, AnswerState, GitAction

### Community 62 - "SEInvalidBranchProtectionException"
Cohesion: 0.17
Nodes (7): SEBranchProtectionInvalidBranch, SEBranchProtectionInvalidForcePushAllowed, SEBranchProtectionInvalidNotes, SEBranchProtectionInvalidRequiredApprovals, SEBranchProtectionInvalidRequiredChecks, SEBranchProtectionInvalidSignedCommits, SEInvalidBranchProtectionException

### Community 64 - "SEInvalidTopicQuestionException"
Cohesion: 0.17
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 65 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 68 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 69 - "SEInvalidRuleReportException"
Cohesion: 0.17
Nodes (7): SEInvalidRuleReportException, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath, SERuleReportInvalidStatementLinesMax

### Community 70 - "SEInvalidSetupStateException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 71 - "SEInvalidSetupSummaryException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 78 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 82 - "SEInvalidCatalogException"
Cohesion: 0.20
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 83 - "SEInvalidCoverageRowException"
Cohesion: 0.20
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 84 - "SEInvalidProjectFactsException"
Cohesion: 0.20
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 86 - "SEInvalidQuestionOptionException"
Cohesion: 0.20
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 87 - "SEInvalidPackDescriptionException"
Cohesion: 0.20
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 88 - "SEInvalidDoctorCheckException"
Cohesion: 0.20
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 89 - "SEInvalidDiagnosticException"
Cohesion: 0.20
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 90 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 91 - "SEInvalidWorktreeException"
Cohesion: 0.20
Nodes (6): SEInvalidWorktreeException, SEWorktreeInvalidBaseTree, SEWorktreeInvalidPath, SEWorktreeInvalidStartCommit, SEWorktreeInvalidTask, SEWorktreeInvalidTicket

### Community 92 - "SEInvalidRuleEntryException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle

### Community 93 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 94 - "SEInvalidRulePageException"
Cohesion: 0.20
Nodes (6): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy

### Community 98 - "SEInvalidRulesConfigException"
Cohesion: 0.22
Nodes (6): SEInvalidRulesConfigException, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

### Community 102 - "git_adapters/enums.py"
Cohesion: 0.26
Nodes (5): CheckState, GitAccountKind, GitCaller, GitHostCapability, PullRequestState

### Community 104 - "hscaffold_exceptions"
Cohesion: 0.18
Nodes (4): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEEnforcementRegistryInvalidRules, SEInvalidEnforcementRegistryException

### Community 110 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 111 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 112 - "SEInvalidHeadlessCommandException"
Cohesion: 0.23
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 113 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 115 - "SEInvalidCheckRunException"
Cohesion: 0.23
Nodes (5): SECheckRunInvalidAddress, SECheckRunInvalidName, SECheckRunInvalidRunAt, SECheckRunInvalidState, SEInvalidCheckRunException

### Community 116 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidInstead, SEDegradationInvalidOff, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 117 - "SEInvalidWorkflowRunException"
Cohesion: 0.23
Nodes (5): SEInvalidWorkflowRunException, SEWorkflowRunInvalidAddress, SEWorkflowRunInvalidId, SEWorkflowRunInvalidState, SEWorkflowRunInvalidWorkflow

### Community 118 - "SEInvalidFragmentTopicException"
Cohesion: 0.23
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 120 - "SEInvalidCiStepException"
Cohesion: 0.23
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 121 - "SEInvalidCodeItemException"
Cohesion: 0.23
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 122 - "language_pack_errors.py"
Cohesion: 0.21
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 123 - "SEInvalidPackSettingException"
Cohesion: 0.23
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 124 - "SEInvalidToolchainCommandException"
Cohesion: 0.23
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 126 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 127 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 130 - "SEInvalidGapChangeException"
Cohesion: 0.23
Nodes (5): SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException

### Community 131 - "SEInvalidCheckResultException"
Cohesion: 0.23
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 132 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.23
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 135 - "SEInvalidGitConfigException"
Cohesion: 0.25
Nodes (5): SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 145 - "SEInvalidAgentOutputException"
Cohesion: 0.27
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 146 - "SEInvalidLackException"
Cohesion: 0.27
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 148 - "SEInvalidFixedCommandResultException"
Cohesion: 0.27
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 149 - "SEInvalidGitAccessException"
Cohesion: 0.27
Nodes (4): SEGitAccessInvalidAccount, SEGitAccessInvalidNeededScopes, SEGitAccessInvalidScopes, SEInvalidGitAccessException

### Community 150 - "SEInvalidGitAccountException"
Cohesion: 0.27
Nodes (4): SEGitAccountInvalidDisplayName, SEGitAccountInvalidKind, SEGitAccountInvalidLogin, SEInvalidGitAccountException

### Community 151 - "SEInvalidGitHostDescriptionException"
Cohesion: 0.27
Nodes (4): SEGitHostDescriptionInvalidCapabilities, SEGitHostDescriptionInvalidId, SEGitHostDescriptionInvalidInterfaceVersion, SEInvalidGitHostDescriptionException

### Community 152 - "SEInvalidPipelineFileException"
Cohesion: 0.27
Nodes (4): SEInvalidPipelineFileException, SEPipelineFileInvalidKind, SEPipelineFileInvalidPath, SEPipelineFileInvalidTemplate

### Community 154 - "SEInvalidCoverageException"
Cohesion: 0.27
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 155 - "SEInvalidTopicOptionException"
Cohesion: 0.27
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 156 - "SEInvalidScanFindingException"
Cohesion: 0.27
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 157 - "SEInvalidScanMarkerException"
Cohesion: 0.27
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 158 - "SEInvalidPackRuleException"
Cohesion: 0.27
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 159 - "SEInvalidSkeletonFileException"
Cohesion: 0.27
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 160 - "SEInvalidFileChangeException"
Cohesion: 0.27
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 161 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 162 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 163 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 164 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 165 - "SEInvalidGitRefusalException"
Cohesion: 0.27
Nodes (4): SEGitRefusalInvalidAction, SEGitRefusalInvalidAt, SEGitRefusalInvalidTask, SEInvalidGitRefusalException

### Community 166 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 167 - "SEInvalidEnforcerException"
Cohesion: 0.27
Nodes (4): SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat, SEInvalidEnforcerException

### Community 168 - "SEInvalidLanguageChoiceException"
Cohesion: 0.27
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 169 - "SEInvalidSummaryClashException"
Cohesion: 0.27
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 170 - "SEInvalidWizardAnswersException"
Cohesion: 0.27
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 172 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 173 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 176 - "PageKind"
Cohesion: 0.33
Nodes (3): PageKind, TopicGroup, TopicPart

### Community 178 - "summaries/enums.py"
Cohesion: 0.33
Nodes (3): SummaryChoice, SummaryGroupKind, SummaryStep

### Community 180 - "SEInvalidApprovalException"
Cohesion: 0.32
Nodes (3): SEApprovalInvalidAccount, SEApprovalInvalidApprovedAt, SEInvalidApprovalException

### Community 181 - "SEInvalidGitBranchException"
Cohesion: 0.32
Nodes (3): SEGitBranchInvalidCommit, SEGitBranchInvalidName, SEInvalidGitBranchException

### Community 182 - "SEInvalidGitIssueException"
Cohesion: 0.32
Nodes (3): SEGitIssueInvalidAddress, SEGitIssueInvalidNumber, SEInvalidGitIssueException

### Community 184 - "SEInvalidFragmentException"
Cohesion: 0.32
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 185 - "SEInvalidPackRecognitionException"
Cohesion: 0.32
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 186 - "SEInvalidScopeRootsException"
Cohesion: 0.32
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 187 - "SEInvalidPackOwnershipException"
Cohesion: 0.32
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 188 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

### Community 192 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 195 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **307 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SetupStep` connect `SetupStep` to `SetupState`, `SetupStepState`, `.needs_run`, `field_validator`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Should `RelativePath` be split into smaller, more focused modules?**
  _Cohesion score 0.05224963715529753 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecord` connect `InterviewRecord` to `.decisions`, `.is_confirmable`, `InterviewAnswer`, `.validate_confirmation`, `record.py`, `.open_topics`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Should `SafetyScanFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `Topic` connect `Topic` to `Catalog`, `InterviewModel`, `TopicCondition`, `hscaffold_models_interview_interview_model`, `TopicQuestion`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Should `InterviewQuestion` be split into smaller, more focused modules?**
  _Cohesion score 0.0666049953746531 - nodes in this community are weakly interconnected._
- **Should `Manifest` be split into smaller, more focused modules?**
  _Cohesion score 0.06567992599444958 - nodes in this community are weakly interconnected._