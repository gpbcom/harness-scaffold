from __future__ import annotations

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.payload.mutation.exception import (
    SEInvalidMutationPayloadException,
    SEMutationPayloadInvalidClientMutationId,
)
from hscaffold.model.extension.adapter.pm.github.payload.mutation.mutation import MutationPayload


class TestMutationPayload:
    def test_defaults(self) -> None:
        assert MutationPayload().client_mutation_id is None
        assert MutationPayload.model_validate({}).client_mutation_id is None

    @pytest.mark.parametrize("sent", ["mutation-1", " mutation-1 ", ""])
    def test_full_valid_construction(self, sent: str) -> None:
        by_key = MutationPayload.model_validate({"clientMutationId": sent})
        by_name = MutationPayload(client_mutation_id=sent)
        assert by_key == by_name
        assert by_key.client_mutation_id == sent

    def test_none_becomes_the_default(self) -> None:
        assert MutationPayload.model_validate({"clientMutationId": None}).client_mutation_id is None

    @pytest.mark.parametrize("value", [3, True, [], {}])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEMutationPayloadInvalidClientMutationId) as raised:
            MutationPayload.model_validate({"clientMutationId": value})
        assert isinstance(raised.value, SEInvalidMutationPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            MutationPayload.model_validate({"clientMutationId": "mutation-1", "colour": "red"})

    @pytest.mark.parametrize("sent", ["mutation-1", None])
    def test_round_trip(self, sent: JsonValue) -> None:
        model = MutationPayload.model_validate({"clientMutationId": sent})
        assert model.model_dump() == {"clientMutationId": sent}
        assert MutationPayload.model_validate(model.model_dump()) == model
        assert MutationPayload.model_validate_json(model.model_dump_json()) == model
