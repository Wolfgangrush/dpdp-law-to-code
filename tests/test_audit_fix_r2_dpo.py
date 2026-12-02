"""Break-it fix r2 step 1 — Sec 10(2)(a) must fail closed on has_appointed_dpo.

02-Dec-2026 break-it attack: check_sec_10_2_a_dpo() never read
has_appointed_dpo, so a record with has_appointed_dpo=False and the four
dpo_* facts True was reported compliant. A compliance checker must fail
closed: when the appointment fact is unknown/False, it is NOT complied with.
"""

from __future__ import annotations

from dpdp.sdf import check_sec_10_2_a_dpo
from dpdp.types import SDFContext


def _sdf_context(**overrides) -> SDFContext:
    """Low-volume context with the four dpo_* sub-clause facts True."""
    defaults = dict(
        volume_of_personal_data_processed=100,
        sensitivity_of_personal_data=0.1,
        risk_to_rights_of_data_principals=0.1,
        risk_to_sovereignty_or_integrity=0.0,
        risk_to_electoral_democracy=0.0,
        risk_to_state_security=0.0,
        risk_to_public_order=0.0,
        dpo_represents_sdf_under_act=True,
        dpo_based_in_india=True,
        dpo_accountable_to_board=True,
        dpo_is_grievance_contact=True,
    )
    defaults.update(overrides)
    return SDFContext(**defaults)


class TestSec10_2_a_FailClosedOnAppointment:
    def test_not_appointed_all_dpo_facts_true_not_compliant(self):
        """(a) has_appointed_dpo=False + all four dpo_* facts True → not compliant."""
        ctx = _sdf_context(has_appointed_dpo=False)
        result = check_sec_10_2_a_dpo(ctx)
        assert not result.compliant
        assert result.section == "Sec 10(2)(a)"

    def test_appointed_all_dpo_facts_true_compliant(self):
        """(b) has_appointed_dpo=True + all four dpo_* facts True → compliant."""
        ctx = _sdf_context(has_appointed_dpo=True)
        result = check_sec_10_2_a_dpo(ctx)
        assert result.compliant
        assert all(r.compliant for r in result.sub_results)

    def test_default_context_not_compliant(self):
        """(c) empty/default context (no DPO appointed) → not compliant."""
        ctx = SDFContext(
            volume_of_personal_data_processed=0,
            sensitivity_of_personal_data=0.0,
            risk_to_rights_of_data_principals=0.0,
            risk_to_sovereignty_or_integrity=0.0,
            risk_to_electoral_democracy=0.0,
            risk_to_state_security=0.0,
            risk_to_public_order=0.0,
        )
        result = check_sec_10_2_a_dpo(ctx)
        assert not result.compliant
