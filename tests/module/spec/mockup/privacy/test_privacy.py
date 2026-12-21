from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.mockup.privacy.enums import PrivacyKind
from hscaffold.model.module.spec.mockup.privacy.finding.finding import PrivacyFinding
from hscaffold.model.module.spec.mockup.privacy.privacy import MockupPrivacy
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan


class TestPrivacyScan:
    VALID_CARD = "4111 1111 1111 1111"
    INVALID_CARD = "4111 1111 1111 1112"

    def a_scan(self) -> PrivacyScan:
        catalog = MockupPrivacy(
            **{
                "reserved-domains": ["example.com", "example.org", "example.net"],
                "reserved-tlds": ["test", "invalid"],
                "fictional-phone-prefixes": ["155501"],
            }
        )
        return PrivacyScan(catalog)

    def kinds_and_texts(self, findings: List[PrivacyFinding]) -> List[tuple]:
        return [(finding.kind, finding.text) for finding in findings]

    def test_the_fictional_alex_address_passes(self) -> None:
        assert self.a_scan().scan("<p>alex@example.test</p>") == []

    def test_a_real_looking_address_gives_one_email_finding_with_its_text(self) -> None:
        findings = self.a_scan().scan("<p>Write to jane.doe@acme-corp.com today</p>")

        assert self.kinds_and_texts(findings) == [(PrivacyKind.EMAIL, "jane.doe@acme-corp.com")]

    @pytest.mark.parametrize(
        "address",
        [
            "a@example.com",
            "a@mail.example.com",
            "a@deep.sub.example.org",
            "a@shop.example.net",
            "a@acme.test",
            "a@mail.acme.invalid",
            "a@EXAMPLE.COM",
        ],
    )
    def test_reserved_domains_and_tlds_pass(self, address: str) -> None:
        assert self.a_scan().scan(f"<p>{address}</p>") == []

    @pytest.mark.parametrize(
        "domain",
        ["example.com", "Sub.Example.ORG", "a.b.example.net", "x.test", "x.invalid"],
    )
    def test_is_reserved_accepts_reserved_domains_in_any_case(self, domain: str) -> None:
        assert self.a_scan().is_reserved(domain) is True

    @pytest.mark.parametrize("domain", ["acme-corp.com", "notexample.com", "example.com.evil.io", "gmail.com"])
    def test_is_reserved_refuses_other_domains(self, domain: str) -> None:
        assert self.a_scan().is_reserved(domain) is False

    @pytest.mark.parametrize(
        "html",
        [
            "<head><title>jane@acme-corp.com</title></head><body><p>Hi</p></body>",
            "<script>var a = 'jane@acme-corp.com';</script>",
            "<style>/* jane@acme-corp.com */</style>",
        ],
    )
    def test_an_address_in_a_hidden_element_is_not_visible(self, html: str) -> None:
        scan = self.a_scan()

        assert "acme-corp" not in scan.visible_text(html)
        assert scan.scan(html) == []

    @pytest.mark.parametrize(
        "html",
        [
            '<img alt="jane@acme-corp.com">',
            '<a title="jane@acme-corp.com">link</a>',
            '<input placeholder="jane@acme-corp.com">',
            '<input value="jane@acme-corp.com">',
            '<button aria-label="jane@acme-corp.com">go</button>',
        ],
    )
    def test_an_address_in_a_visible_attribute_is_found(self, html: str) -> None:
        findings = self.a_scan().scan(html)

        assert self.kinds_and_texts(findings) == [(PrivacyKind.EMAIL, "jane@acme-corp.com")]

    def test_the_visible_text_keeps_document_order_and_joins_with_newlines(self) -> None:
        text = self.a_scan().visible_text('<p>one</p><script>x</script><img alt="two"><p>three</p>')

        assert text.split("\n") == ["one", "two", "three"]

    @pytest.mark.parametrize("number", ["+44 20 7946 0958", "+33-1-23-45-67-89", "+1 (415) 555 2671"])
    def test_an_international_number_without_a_fictional_prefix_gives_phone(self, number: str) -> None:
        findings = self.a_scan().scan(f"<p>Call {number}</p>")

        assert self.kinds_and_texts(findings) == [(PrivacyKind.PHONE, number)]

    def test_a_number_with_the_fictional_prefix_passes(self) -> None:
        assert self.a_scan().scan("<p>+1 555 0123</p>") == []

    @pytest.mark.parametrize("card", ["4111 1111 1111 1111", "4111-1111-1111-1111", "4111111111111111"])
    def test_a_sixteen_digit_number_passing_luhn_gives_card(self, card: str) -> None:
        findings = self.a_scan().scan(f"<p>Card {card}</p>")

        assert self.kinds_and_texts(findings) == [(PrivacyKind.CARD, card)]

    @pytest.mark.parametrize("card", ["4111 1111 1111 1112", "4111-1111-1111-1112"])
    def test_a_sixteen_digit_number_failing_luhn_passes(self, card: str) -> None:
        assert self.a_scan().scan(f"<p>Card {card}</p>") == []

    def test_findings_come_in_order_of_appearance(self) -> None:
        html = f"<p>{self.VALID_CARD}</p><p>jane@acme-corp.com</p><p>+44 20 7946 0958</p>"

        kinds = [finding.kind for finding in self.a_scan().scan(html)]

        assert kinds == [PrivacyKind.CARD, PrivacyKind.EMAIL, PrivacyKind.PHONE]

    def test_a_page_without_personal_data_has_no_finding(self) -> None:
        assert self.a_scan().scan("<h1>Orders</h1><p>Total 1 250,00</p>") == []

    def test_without_a_catalogue_the_default_one_is_read_from_the_app_configuration(self) -> None:
        catalog = PrivacyScan().privacy_catalog()

        assert list(catalog.reserved_domains) == ["example.com", "example.org", "example.net"]
        assert list(catalog.reserved_tlds) == ["test", "invalid"]
        assert list(catalog.fictional_phone_prefixes) == ["155501"]

    def test_the_default_catalogue_is_cached(self) -> None:
        scan = PrivacyScan()

        assert scan.privacy_catalog() is scan.privacy_catalog()

    def test_the_default_catalogue_judges_the_fictional_address(self) -> None:
        scan = PrivacyScan()

        assert scan.scan("<p>alex@example.test</p>") == []
        assert len(scan.scan("<p>jane.doe@acme-corp.com</p>")) == 1
