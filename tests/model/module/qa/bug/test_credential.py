from __future__ import annotations

# Standard library imports
from typing import Callable, Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.exception import SEBugReportCredential

FINGERPRINT = "amb-5c0d2f19a7e3b641"
SECRETS: Dict[str, str] = {
    "token": "to" + "ken=" + "A1b2C3d4" + "E5f6G7h8I9j0",
    "cookie": "Coo" + "kie: sess" + "ionid=" + "a1b2c3d4e5f6a7b8",
    "authorization": "Authori" + "zation: Ba" + "sic " + "dXNlcjpw" + "YXNzd29yZDEyMw==",
    "bearer": "Bea" + "rer " + "abcdEFGH" + "1234ijkl" + "5678mnop",
    "jwt": "ey" + "JhbGciOiJIUzI1NiJ9" + "." + "eyJzdWIiOiIxMjM0NTY3ODkwIn0" + "." + "abcdefghij1234567890",
}
PLANTERS: Dict[str, Callable[[str], Dict[str, JsonValue]]] = {
    "actual": lambda secret: {"actual": f"The page showed {secret} in the header."},
    "steps": lambda secret: {"steps": ["Open the page.", f"Send {secret} to the server."]},
    "evidence": lambda secret: {"evidence": [f"https://example.test/trace?{secret}"]},
}


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "fingerprint": FINGERPRINT,
        "kind": "ambiguity",
        "persona": "field-technician",
        "expected": "The page opens.",
        "actual": "The page stays blank.",
        "steps": ["Open the page."],
        "scenario": "SC-1.4-TECH-0042",
        "rule-refs": ["BR-F8-03"],
        "evidence": [],
        "occurrences": [{"run": "run-0042", "build": "build-7", "date": "2026-12-18"}],
        "replay": f"hscaffold qa replay {FINGERPRINT}",
        "state": "reported",
    }
    data.update(changes)
    return data


class TestBugCredential:
    @pytest.mark.parametrize("place", sorted(PLANTERS))
    @pytest.mark.parametrize("secret", sorted(SECRETS))
    def test_a_planted_credential_is_refused(self, secret: str, place: str) -> None:
        with pytest.raises(SEBugReportCredential):
            BugReport.model_validate(a_data(**PLANTERS[place](SECRETS[secret])))

    @pytest.mark.parametrize("place", sorted(PLANTERS))
    @pytest.mark.parametrize("secret", sorted(SECRETS))
    def test_the_message_names_the_key_and_never_holds_the_value(self, secret: str, place: str) -> None:
        with pytest.raises(SEBugReportCredential) as caught:
            BugReport.model_validate(a_data(**PLANTERS[place](SECRETS[secret])))
        message = str(caught.value)
        assert place in message
        assert SECRETS[secret] not in message
        assert SECRETS[secret].split(" ")[-1] not in message

    def test_a_credential_in_a_nested_value_names_the_top_level_key(self) -> None:
        occurrences: JsonValue = [{"run": "run-1", "build": SECRETS["bearer"], "date": "2026-12-18"}]
        with pytest.raises(SEBugReportCredential, match="occurrences") as caught:
            BugReport.model_validate(a_data(occurrences=occurrences))
        assert SECRETS["bearer"] not in str(caught.value)

    def test_the_credential_patterns_are_declared(self) -> None:
        assert len(BugReport.CREDENTIAL_PATTERNS) >= 1

    @pytest.mark.parametrize(
        "sentence",
        [
            "The token field is empty.",
            "The cookie banner hides the button.",
            "Basic usage of the page fails.",
            "The authorisation page is slow.",
            "The user token counter shows zero.",
        ],
    )
    def test_ordinary_sentences_with_the_words_load(self, sentence: str) -> None:
        steps: JsonValue = ["Open the page.", sentence]
        assert BugReport.model_validate(a_data(actual=sentence, steps=steps)).actual == sentence
