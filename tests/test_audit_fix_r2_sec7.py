"""Audit fix r2 — Sec 7(d) and Sec 7(e) must fail closed.

Before the fix, both limbs were fed record.has_other_lawful_basis (default
True) as a weak proxy, so an empty record passed s.7(d) and s.7(e).
"""

from dpdp.legitimate import check_legitimate_use
from dpdp.types import LegitimateUseCase, LegitimateUseRecord


def _record(case, **kwargs):
    return LegitimateUseRecord(
        asserted_case=case,
        purpose_description="test purpose",
        **kwargs,
    )


def test_7d_empty_record_does_not_pass():
    result = check_legitimate_use(
        _record(LegitimateUseCase.LEGAL_DISCLOSURE_TO_STATE)
    )
    assert result.compliant is False
    assert result.section == "Sec 7(d)"


def test_7e_empty_record_does_not_pass():
    result = check_legitimate_use(
        _record(LegitimateUseCase.COURT_JUDGMENT_COMPLIANCE)
    )
    assert result.compliant is False
    assert result.section == "Sec 7(e)"


def test_7d_passes_with_statutory_disclosure_obligation():
    result = check_legitimate_use(
        _record(
            LegitimateUseCase.LEGAL_DISCLOSURE_TO_STATE,
            has_statutory_disclosure_obligation=True,
        )
    )
    assert result.compliant is True
    assert result.section == "Sec 7(d)"


def test_7e_passes_with_judgment_or_order():
    result = check_legitimate_use(
        _record(
            LegitimateUseCase.COURT_JUDGMENT_COMPLIANCE,
            has_judgment_or_order=True,
        )
    )
    assert result.compliant is True
    assert result.section == "Sec 7(e)"
