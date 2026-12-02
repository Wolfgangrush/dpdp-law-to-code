"""Audit fix r2, step 2 — Sec 10(2)(c)(iii) other-measures check (dpdp.sdf).

Fixes the break-it attack finding (02-Dec-2026) on check_sec_10_2_d_other_measures:
  1. the check cited "Sec 10(2)(d)", a clause that does not exist — the
     subject (other measures as may be prescribed) is Sec 10(2)(c)(iii)
  2. the check passed when the fact was unknown (getattr default True) —
     a compliance checker must fail closed

Covers:
  - section + citation say 10(2)(c)(iii)
  - a context without complies_with_other_prescribed_measures is NOT compliant
  - a context with complies_with_other_prescribed_measures True is compliant
"""

from __future__ import annotations

from dpdp.sdf import check_sec_10_2_d_other_measures, check_sdf_obligations
from dpdp.types import SDFContext


def _context(**overrides) -> SDFContext:
    """Small shop with 100 records — low SDF risk (same shape as test_sdf)."""
    ctx = SDFContext(
        volume_of_personal_data_processed=100,
        sensitivity_of_personal_data=0.1,
        risk_to_rights_of_data_principals=0.1,
        risk_to_sovereignty_or_integrity=0.0,
        risk_to_electoral_democracy=0.0,
        risk_to_state_security=0.0,
        risk_to_public_order=0.0,
    )
    # complies_with_other_prescribed_measures is not yet a declared field of
    # the frozen SDFContext; attach it the way the getattr proxy expects.
    for key, value in overrides.items():
        object.__setattr__(ctx, key, value)
    return ctx


def test_section_and_citation_name_10_2_c_iii():
    """(a) the result's section and citation say 10(2)(c)(iii), not 10(2)(d)."""
    result = check_sec_10_2_d_other_measures(_context())
    assert result.section == "Sec 10(2)(c)(iii)"
    assert result.citation == "DPDP Act 2023, Sec 10(2)(c)(iii)"
    assert "10(2)(d)" not in result.section + result.citation + result.reason


def test_unknown_fact_fails_closed():
    """(b) a context without the fact is not compliant (fail closed)."""
    ctx = _context()
    assert not hasattr(ctx, "complies_with_other_prescribed_measures")
    result = check_sec_10_2_d_other_measures(ctx)
    assert not result.compliant
    assert "10(2)(c)(iii)" in result.reason


def test_known_fact_true_is_compliant():
    """(c) a context with complies_with_other_prescribed_measures True is compliant."""
    ctx = _context(complies_with_other_prescribed_measures=True)
    result = check_sec_10_2_d_other_measures(ctx)
    assert result.compliant


def test_all_obligations_with_fact_true_is_compliant():
    """Positive composite path: every obligation field set AND the
    other-measures fact known True → Sec 10(2) obligations compliant."""
    ctx = _context(
        has_appointed_dpo=True,
        dpo_represents_sdf_under_act=True,
        dpo_based_in_india=True,
        dpo_accountable_to_board=True,
        dpo_is_grievance_contact=True,
        has_appointed_data_auditor=True,
        conducts_periodic_dpia=True,
        conducts_periodic_audit=True,
        complies_with_other_prescribed_measures=True,
    )
    result = check_sdf_obligations(ctx)
    assert result.compliant
    assert result.section == "Sec 10(2)"
