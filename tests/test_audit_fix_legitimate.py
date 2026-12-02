"""Sec 7 legitimate uses — audit-fix tests for the master dispatcher.

Covers the three government/employment limbs that read dedicated record
fields (added to LegitimateUseRecord alongside the Sec 7 fixes):

  - Sec 7(g) epidemic / public health emergency (is_government_health_measure)
  - Sec 7(h) disaster / breakdown of public order (is_government_disaster_measure)
  - Sec 7(i) employment purposes (is_employment_related + is_employer_employee_relationship)

Every record carries a purpose_description string.
"""

from __future__ import annotations

from dpdp.legitimate import check_legitimate_use
from dpdp.types import LegitimateUseCase, LegitimateUseRecord


# ═══════════════════════════════════════════════════════════════════════════
# Sec 7(g) — Epidemic / outbreak / public health threat
# ═══════════════════════════════════════════════════════════════════════════


def test_7g_master_pass_government_health_measure():
    """Sec 7(g): government health measure during epidemic → compliant."""
    record = LegitimateUseRecord(
        asserted_case=LegitimateUseCase.EPIDEMIC_PUBLIC_HEALTH_EMERGENCY,
        purpose_description="government vaccination drive during a declared epidemic",
        is_government_health_measure=True,
    )
    result = check_legitimate_use(record)
    assert result.compliant is True
    assert result.section == "Sec 7(g)"


def test_7g_master_fail_private_health_measure():
    """Sec 7(g): private (non-government) health measure → not compliant."""
    record = LegitimateUseRecord(
        asserted_case=LegitimateUseCase.EPIDEMIC_PUBLIC_HEALTH_EMERGENCY,
        purpose_description="private clinic advertising during an outbreak",
        is_government_health_measure=False,
    )
    result = check_legitimate_use(record)
    assert result.compliant is False
    assert result.section == "Sec 7(g)"


# ═══════════════════════════════════════════════════════════════════════════
# Sec 7(h) — Disaster / breakdown of public order
# ═══════════════════════════════════════════════════════════════════════════


def test_7h_master_pass_government_disaster_measure():
    """Sec 7(h): government disaster measure → compliant."""
    record = LegitimateUseRecord(
        asserted_case=LegitimateUseCase.DISASTER_OR_BREAKDOWN_OF_PUBLIC_ORDER,
        purpose_description="government relief camp during a cyclone",
        is_government_disaster_measure=True,
    )
    result = check_legitimate_use(record)
    assert result.compliant is True
    assert result.section == "Sec 7(h)"


def test_7h_master_fail_private_disaster_measure():
    """Sec 7(h): private (non-government) disaster initiative → not compliant."""
    record = LegitimateUseRecord(
        asserted_case=LegitimateUseCase.DISASTER_OR_BREAKDOWN_OF_PUBLIC_ORDER,
        purpose_description="NGO volunteer database maintained by a private firm",
        is_government_disaster_measure=False,
    )
    result = check_legitimate_use(record)
    assert result.compliant is False
    assert result.section == "Sec 7(h)"


# ═══════════════════════════════════════════════════════════════════════════
# Sec 7(i) — Employment purposes
# ═══════════════════════════════════════════════════════════════════════════


def test_7i_master_pass_employer_employee():
    """Sec 7(i): employment-related processing with employer-employee relationship → compliant."""
    record = LegitimateUseRecord(
        asserted_case=LegitimateUseCase.EMPLOYMENT_PURPOSES,
        purpose_description="employer payroll and leave records for current employees",
        is_employment_related=True,
        is_employer_employee_relationship=True,
    )
    result = check_legitimate_use(record)
    assert result.compliant is True
    assert result.section == "Sec 7(i)"


def test_7i_master_fail_contractor():
    """Sec 7(i): employment-related but no employer-employee relationship (contractor) → not compliant."""
    record = LegitimateUseRecord(
        asserted_case=LegitimateUseCase.EMPLOYMENT_PURPOSES,
        purpose_description="contractor onboarding file",
        is_employment_related=True,
        is_employer_employee_relationship=False,
    )
    result = check_legitimate_use(record)
    assert result.compliant is False
    assert result.section == "Sec 7(i)"
