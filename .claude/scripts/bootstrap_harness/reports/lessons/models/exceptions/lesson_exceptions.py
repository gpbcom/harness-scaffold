from __future__ import annotations


class SEInvalidLessonException(ValueError):
    """Exception raised when an invalid Lesson is provided."""


class SELessonUnknown(SEInvalidLessonException):
    """Exception raised when a lesson ID names no lesson of the page."""


class SELessonsPageUnreadable(SEInvalidLessonException):
    """Exception raised when the lessons page is not in the shape ``lessons.py`` writes."""
