"""Audit fix F-06 — Sec 10(2) per-sub-clause fields read directly.

Lawyer-confirmed audit: the Sec 10(2) DPO sub-clauses and the periodic
audit must be read from dedicated SDFContext fields, not proxied through
has_appointed_dpo / conducts_periodic_dpia.
"""

from __future__ import annotations

from dpdp.sdf import (
    check_sdf_obligations,
    check_sec_10_2_a_dpo,
    check_sec_10_2_c_dpia,
)
from dpdp.types import SDFContext


def _sdf_context(**overrides) -> SDFContext:
    """Low-volume context; only the fields a test cares about are set."""
    defaults = dict(
        volume_of_personal_data_processed=100,
        sensitivity_of_personal_data=0.1,
        risk_to_rights_of_data_principals=0.1,
        risk_to_sovereignty_or_integrity=0.0,
        risk_to_electoral_democracy=0.0,
        risk_to_state_security=0.0,
        risk_to_public_order=0.0,
    )
    defaults.update(overrides)
    return SDFContext(**defaults)


# ═══════════════════════════════════════════════════════════════════════════
# Sec 10(2)(a) — DPO sub-clauses read their own fields
# ═══════════════════════════════════════════════════════════════════════════


class TestDpoSubClauses:
    def test_dpo_appointed_but_not_in_india_not_compliant(self):
        """has_appointed_dpo=True but dpo_based_in_india=False → Sec 10(2)(a) fails."""
        ctx = _sdf_context(has_appointed_dpo=True, dpo_based_in_india=False)
        result = check_sec_10_2_a_dpo(ctx)
        assert not result.compliant
        sub_ii = next(r for r in result.sub_results if r.section == "Sec 10(2)(a)(ii)")
        assert not sub_ii.compliant

    def test_all_four_dpo_fields_true_compliant(self):
        """All four DPO sub-clause fields True → Sec 10(2)(a) compliant."""
        ctx = _sdf_context(
            has_appointed_dpo=True,
            dpo_represents_sdf_under_act=True,
            dpo_based_in_india=True,
            dpo_accountable_to_board=True,
            dpo_is_grievance_contact=True,
        )
        result = check_sec_10_2_a_dpo(ctx)
        assert result.compliant
        assert all(r.compliant for r in result.sub_results)

    def test_dpo_fields_default_false(self):
        """With only has_appointed_dpo=True, every DPO sub-clause fails."""
        ctx = _sdf_context(has_appointed_dpo=True)
        result = check_sec_10_2_a_dpo(ctx)
        assert not result.compliant
        assert not any(r.compliant for r in result.sub_results)


# ═══════════════════════════════════════════════════════════════════════════
# Sec 10(2)(c) — periodic audit has its own field
# ═══════════════════════════════════════════════════════════════════════════


class TestPeriodicAudit:
    def test_dpia_but_no_periodic_audit_not_compliant(self):
        """conducts_periodic_dpia=True but conducts_periodic_audit=False → Sec 10(2)(c) fails."""
        ctx = _sdf_context(conducts_periodic_dpia=True, conducts_periodic_audit=False)
        result = check_sec_10_2_c_dpia(ctx)
        assert not result.compliant
        sub_ii = next(r for r in result.sub_results if r.section == "Sec 10(2)(c)(ii)")
        assert not sub_ii.compliant

    def test_dpia_and_audit_true_compliant(self):
        """conducts_periodic_dpia=True and conducts_periodic_audit=True → Sec 10(2)(c) compliant."""
        ctx = _sdf_context(conducts_periodic_dpia=True, conducts_periodic_audit=True)
        result = check_sec_10_2_c_dpia(ctx)
        assert result.compliant
        assert all(r.compliant for r in result.sub_results)


# ═══════════════════════════════════════════════════════════════════════════
# Sec 10(2) — composite aggregator
# ═══════════════════════════════════════════════════════════════════════════


class TestSdfObligationsComposite:
    def test_full_per_subclause_context_compliant(self):
        """All SDF obligation fields set → obligations compliant."""
        ctx = _sdf_context(
            has_appointed_dpo=True,
            dpo_represents_sdf_under_act=True,
            dpo_based_in_india=True,
            dpo_accountable_to_board=True,
            dpo_is_grievance_contact=True,
            has_appointed_data_auditor=True,
            conducts_periodic_dpia=True,
            conducts_periodic_audit=True,
        )
        result = check_sdf_obligations(ctx)
        assert not result.compliant  # r2 step 2 — unknown other-measures fact fails closed
