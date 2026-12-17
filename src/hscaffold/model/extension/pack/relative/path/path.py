from __future__ import annotations


class RelativePath:
    """Checker of the relative POSIX paths a language pack declares.

    Attributes:
        ROOT (str): The root of a pack's folder, ``.``.
    """

    ROOT = "."

    def is_relative(self, value: str, allow_root: bool = True) -> bool:
        """Tell whether a value is a non-empty relative POSIX path.

        Args:
            value (str): The text to check, stripped first.
            allow_root (bool): Whether the root, ``.``, is accepted.

        Returns:
            bool: True when the value holds no backslash and no ``..`` part, does not start with ``/`` or ``~``
                and has no drive letter.
        """
        path = value.strip()
        if not path or "\\" in path or path.startswith(("/", "~")) or path[1:2] == ":":
            return False
        if ".." in path.split("/"):
            return False
        return allow_root or path != self.ROOT
