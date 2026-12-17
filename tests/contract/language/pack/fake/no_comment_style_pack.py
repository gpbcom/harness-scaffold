from __future__ import annotations

# First-party imports
from hscaffold.model.extension.pack.description.description import PackDescription
from tests.contract.language.pack.fake.pack import FakeLanguagePack


class NoCommentStylePack(FakeLanguagePack):
    """A fake pack that declares no comment style for its files."""

    def describe(self) -> PackDescription:
        return super().describe().model_copy(update={"comment_styles": {}})
