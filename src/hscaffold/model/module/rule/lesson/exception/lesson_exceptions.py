from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLessonException(SEInvalidModelException):
    """Exception raised when an invalid Lesson is provided."""


class SELessonInvalidCause(SEInvalidLessonException):
    """Exception raised when an invalid ``cause`` is provided."""


class SELessonInvalidDate(SEInvalidLessonException):
    """Exception raised when an invalid ``date`` is provided."""


class SELessonInvalidFix(SEInvalidLessonException):
    """Exception raised when an invalid ``fix`` is provided."""


class SELessonInvalidNumber(SEInvalidLessonException):
    """Exception raised when an invalid ``number`` is provided."""


class SELessonInvalidRules(SEInvalidLessonException):
    """Exception raised when an invalid ``rules`` is provided."""


class SELessonInvalidSeen(SEInvalidLessonException):
    """Exception raised when an invalid ``seen`` is provided."""


class SELessonInvalidStatus(SEInvalidLessonException):
    """Exception raised when an invalid ``status`` is provided."""


class SELessonInvalidTests(SEInvalidLessonException):
    """Exception raised when an invalid ``tests`` is provided."""


class SELessonInvalidTitle(SEInvalidLessonException):
    """Exception raised when an invalid ``title`` is provided."""


class SELessonInvalidWhat(SEInvalidLessonException):
    """Exception raised when an invalid ``what`` is provided."""
