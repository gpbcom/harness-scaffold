from __future__ import annotations

from hscaffold.engine.managed.exception.generation_errors import (
    SEGenerationError,
    SEGenerationFileUnwritable,
    SEGenerationPackClash,
    SEGenerationPackFolderClash,
    SEGenerationPackOutsideFolders,
)
from hscaffold.engine.managed.exception.manifest_file_errors import (
    SEManifestFileError,
    SEManifestFileMissing,
    SEManifestFileUnparsable,
    SEManifestFileUnreadable,
    SEManifestFileUnwritable,
)
from hscaffold.engine.managed.exception.settings_file_errors import (
    SESettingsFileError,
    SESettingsFileUnparsable,
    SESettingsFileUnreadable,
    SESettingsFileUnsupported,
    SESettingsFileUnwritable,
    SESettingsSpecUnreadable,
)
from hscaffold.engine.managed.exception.template_errors import (
    SETemplateError,
    SETemplateNotFound,
    SETemplateVariableInvalid,
    SETemplateVariableMissing,
)

__all__ = [
    "SEGenerationError",
    "SEGenerationFileUnwritable",
    "SEGenerationPackClash",
    "SEGenerationPackFolderClash",
    "SEGenerationPackOutsideFolders",
    "SEManifestFileError",
    "SEManifestFileMissing",
    "SEManifestFileUnparsable",
    "SEManifestFileUnreadable",
    "SEManifestFileUnwritable",
    "SESettingsFileError",
    "SESettingsFileUnparsable",
    "SESettingsFileUnreadable",
    "SESettingsFileUnsupported",
    "SESettingsFileUnwritable",
    "SESettingsSpecUnreadable",
    "SETemplateError",
    "SETemplateNotFound",
    "SETemplateVariableInvalid",
    "SETemplateVariableMissing",
]
