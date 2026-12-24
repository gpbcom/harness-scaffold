from __future__ import annotations

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class LinearAnswer(LinearModel):
    """Base of the ``data`` object of one Linear GraphQL document, one subclass per document.

    Attributes:
        model_config (ConfigDict): The configuration inherited from ``LinearModel``.

    Notes:
        ``LinearGraphqlClient.execute`` is generic over it (``AnswerT = TypeVar("AnswerT", bound=LinearAnswer)``), so
        only an answer model, never a node model, can be asked for.
    """
