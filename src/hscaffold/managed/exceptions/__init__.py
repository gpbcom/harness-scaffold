from __future__ import annotations

from hscaffold.managed.exceptions.generation_errors import (
    SEGenerationError,
    SEGenerationFileUnwritable,
    SEGenerationPackClash,
    SEGenerationPackFolderClash,
    SEGenerationPackOutsideFolders,
)
from hscaffold.managed.exceptions.manifest_file_errors import (
    SEManifestFileError,
    SEManifestFileMissing,
    SEManifestFileUnparsable,
    SEManifestFileUnreadable,
    SEManifestFileUnwritable,
)
from hscaffold.managed.exceptions.settings_file_errors import (
    SESettingsFileError,
    SESettingsFileUnparsable,
    SESettingsFileUnreadable,
    SESettingsFileUnwritable,
)
from hscaffold.managed.exceptions.template_errors import (
    SETemplateError,
    SETemplateNotFound,
    SETemplateVariableInvalid,
    SETemplateVariableMissing,
)
from hscaffold.managed.exceptions.text_file_errors import (
    SETextFileError,
    SETextFileUnreadable,
    SETextFileUnwritable,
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
    "SESettingsFileUnwritable",
    "SETemplateError",
    "SETemplateNotFound",
    "SETemplateVariableInvalid",
    "SETemplateVariableMissing",
    "SETextFileError",
    "SETextFileUnreadable",
    "SETextFileUnwritable",
]
