from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SESpecError(SEError):
    """Base class for every error raised while creating and checking the specifications folder and its pages.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a specifications failure, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecContentsUnparsable(SESpecError):
    """Raised when the Contents of a folder README is missing or cannot be parsed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a Contents that cannot be parsed, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecFolderForeignFile(SESpecError):
    """Raised when a file that is not a specification is in the specifications folder.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a foreign file, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecFolderInvalid(SESpecError):
    """Raised when the folder given is empty, absolute or has a ``.`` or ``..`` segment.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid folder, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecFolderMissing(SESpecError):
    """Raised when the specifications folder to check does not exist.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing specifications folder, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecIdLockTimeout(SESpecError):
    """Raised when the ID lock is still held after the timeout.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a timed-out ID lock, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecIdRecordUnreadable(SESpecError):
    """Raised when the record of given IDs, ``ids.md``, cannot be read.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable ID record, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecKindCatalogUnreadable(SESpecError):
    """Raised when ``kinds.yaml`` is missing, unreadable, not YAML or invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable kind catalogue, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecKindUnknown(SESpecError):
    """Raised when the kind of a page is not in the catalogue.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unknown kind, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecModuleOff(SESpecError):
    """Raised when ``modules.specs`` is false.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a disabled module, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecNavigationUnparsable(SESpecError):
    """Raised when a README heading, or the heading or footer of the previous page, cannot be parsed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of unparsable navigation, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecOwnerFolderMissing(SESpecError):
    """Raised when the folder of the owner, or its kind folder, does not exist.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a missing owner folder, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecOwnerInvalid(SESpecError):
    """Raised when the owner is missing, malformed, of the wrong type for the kind or given for a kind that takes none.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid owner, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecPageRequestInvalid(SESpecError):
    """Raised when a page request has no kind or title, is given with ``--batch``, or is refused.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an invalid page request, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecPageUnreadable(SESpecError):
    """Raised when a page to check cannot be read as UTF-8 text.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable page, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SESpecPageUnwritable(SESpecError):
    """Raised when a file of the page creation cannot be written, or the page file already exists.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unwritable page, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecTemplateNoSection(SESpecError):
    """Raised when an overriding page template has no ``## `` section.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a template without a section, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecTemplateSectionRemoved(SESpecError):
    """Raised when an overriding page template lacks a required section.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a removed section, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SESpecTemplateSetUnreadable(SESpecError):
    """Raised when the ``templates.yaml`` of a template set is missing, unreadable, not YAML or invalid.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of an unreadable template set, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
