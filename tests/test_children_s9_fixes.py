"""Sec 9 — lawyer-confirmed s.9 fixes.

DPDP Act 2023, Sec 9(4): the Central Government may exempt a class of Data
Fiduciaries from sub-section (1) and/or sub-section (3) ONLY. It can never
exempt anyone from sub-section (2).

DPDP Act 2023, Sec 9(1) proviso: verifiable consent of the parent or lawful
guardian is needed before processing the personal data of a child or a person
with disability who has a lawful guardian. There is NO age limit for the
person-with-disability proviso — it applies to adults (>= 18) as well.
Verified against the official text (2026-12-02).
"""

from __future__ import annotations

from dpdp.children import check_child_processing
from dpdp.types import ChildRecord


def test_sec9_4_exemption_does_not_skip_detrimental_effect():
    """Exempted class + processing likely to cause detrimental effect.

    Sec 9(2) must ALWAYS run for a child, exempted or not — the result
    counts in the final compliant value.
    """
    record = ChildRecord(
        data_principal_age=12,
        has_verifiable_parental_consent=False,
        is_tracking_behavior=True,
        is_targeted_advertising=True,
        is_likely_to_cause_detrimental_effect=True,
        is_class_exempted_by_notification=True,
    )
    r = check_child_processing(record)
    assert r.compliant is False
    sub_sections = {sr.section for sr in r.sub_results}
    assert "Sec 9(2)" in sub_sections
    assert any(
        sr.section == "Sec 9(2)" and sr.compliant is False
        for sr in r.sub_results
    )


def test_sec9_4_exemption_skips_consent_and_tracking_ads():
    """Exempted class: 9(1) parental consent and 9(3) tracking/ads checks
    are skipped; with no detrimental effect the processing is compliant.
    """
    record = ChildRecord(
        data_principal_age=12,
        has_verifiable_parental_consent=False,
        is_tracking_behavior=True,
        is_targeted_advertising=True,
        is_likely_to_cause_detrimental_effect=False,
        is_class_exempted_by_notification=True,
    )
    r = check_child_processing(record)
    assert r.compliant is True
    sub_sections = {sr.section for sr in r.sub_results}
    assert "Sec 9(1)" not in sub_sections
    assert "Sec 9(3)" not in sub_sections
    assert "Sec 9(2)" in sub_sections


def test_sec9_4_exemption_skips_only_9_1_and_9_3():
    """Non-exempted child keeps the full set of checks — regression guard
    that the exemption logic does not leak into normal processing."""
    record = ChildRecord(
        data_principal_age=12,
        has_verifiable_parental_consent=False,
        is_tracking_behavior=True,
        is_targeted_advertising=True,
        is_likely_to_cause_detrimental_effect=False,
        is_class_exempted_by_notification=False,
    )
    r = check_child_processing(record)
    assert r.compliant is False
    sub_sections = {sr.section for sr in r.sub_results}
    assert "Sec 9(1)" in sub_sections
    assert "Sec 9(3)" in sub_sections
    assert "Sec 9(2)" in sub_sections


# ═══════════════════════════════════════════════════════════════════════════
# Sec 9(1) proviso — disability + lawful guardian has NO age limit
# ═══════════════════════════════════════════════════════════════════════════


def test_sec9_1_proviso_adult_guardian_no_consent():
    """Adult (>= 18) person with disability + lawful guardian, no verifiable
    consent — the proviso applies, so the master check fails. There is no
    age limit for the person-with-disability proviso under Sec 9(1).
    """
    record = ChildRecord(
        data_principal_age=30,
        has_verifiable_parental_consent=False,
        is_tracking_behavior=False,
        is_targeted_advertising=False,
        is_likely_to_cause_detrimental_effect=False,
    )
    r = check_child_processing(
        record, is_person_with_disability=True, has_lawful_guardian=True
    )
    assert r.compliant is False
    assert r.section == "Sec 9(1) proviso"
    assert "lawful guardian" in r.reason


def test_sec9_1_proviso_adult_guardian_with_consent():
    """Adult (>= 18) person with disability + lawful guardian, verifiable
    consent obtained — the proviso is satisfied, so the master check passes.
    """
    record = ChildRecord(
        data_principal_age=30,
        has_verifiable_parental_consent=True,
        is_tracking_behavior=False,
        is_targeted_advertising=False,
        is_likely_to_cause_detrimental_effect=False,
    )
    r = check_child_processing(
        record, is_person_with_disability=True, has_lawful_guardian=True
    )
    assert r.compliant is True
    assert r.section == "Sec 9(1) proviso"
    assert "verifiable lawful guardian consent obtained" in r.reason


def test_master_adult_without_disability_not_applicable():
    """Adult (>= 18) who is not a person with disability — Sec 9 does not apply,
    even with all other flags failing. The exact "does not apply" result is
    preserved for anyone without both the disability and guardian flags.
    """
    record = ChildRecord(
        data_principal_age=30,
        has_verifiable_parental_consent=False,
        is_tracking_behavior=True,
        is_targeted_advertising=True,
        is_likely_to_cause_detrimental_effect=True,
    )
    r = check_child_processing(record, is_person_with_disability=False)
    assert r.compliant is True
    assert "does not apply" in r.reason
