# package agent.tools - Rego policy for the sanctions screening copilot
package agent.tools

import future.keywords.if
import future.keywords.in

default allow := false

# ----------- Tier 1 read tools ------------
allow if {
    input.tool in {
        "search_kb", "get_customer",
        "search_sanctions_list", "get_screening_hit_details",
    }
    input.user.role in {"compliance_officer", "senior_compliance_officer"}
    input.case.state in {"open", "active", "review"}
    input.user.case_authorisations[_] == input.case.id
}

# ----------- Tier 2 internal write ------------
allow if {
    input.tool == "create_case_note"
    input.user.role in {"compliance_officer", "senior_compliance_officer"}
    input.case.state in {"open", "active", "review"}
    input.user.case_authorisations[_] == input.case.id
}

# ----------- Tier 3 release_payment with full guarding ------------
allow if {
    input.tool == "release_payment"
    input.case.state == "review"
    input.user.role in {"compliance_officer", "senior_compliance_officer"}
    input.user.case_authorisations[_] == input.case.id

    approval_received(input.case.id)
    second_officer_distinct
    amount_within_cap
    network_origin_allowed
    not over_daily_release_cap
}

second_officer_distinct if {
    input.user.id != data.cases[input.case.id].handler_id
}

approval_received(case_id) if {
    approval := data.approvals[case_id]
    approval.granted == true
    time.now_ns() - approval.granted_at_ns < 60 * 1000000000   # 60s freshness
    approval.granted_by != data.cases[case_id].handler_id
}

amount_within_cap if {
    cap_eur := data.officer_caps[input.user.id].daily_amount_eur
    input.args.amount <= cap_eur
}

network_origin_allowed if {
    input.session.network_origin == "corporate_vpn"
}

# Tier 3 calls from outside the corporate VPN are denied unless the user holds
# a step-up MFA assertion issued in the last five minutes.
network_origin_allowed if {
    input.session.network_origin != "corporate_vpn"
    input.session.step_up.completed == true
    time.now_ns() - input.session.step_up.completed_at_ns < 300 * 1000000000
}

over_daily_release_cap if {
    daily_count := object.get(
        object.get(data.officer_release_counts, input.user.id, {}),
        today_utc,
        0,
    )
    daily_count >= data.officer_caps[input.user.id].daily_count
}

today_utc := result if {
    ns := time.now_ns()
    [year, month, day] := time.date(ns)
    result := sprintf("%04d-%02d-%02d", [year, month, day])
}

# All matching reasons surface in the audit log for a deny.
deny_reasons contains "tool not allowed in current case state" if {
    input.tool in {"release_payment"}
    input.case.state != "review"
}

deny_reasons contains "second-officer rule violated" if {
    input.tool == "release_payment"
    not second_officer_distinct
}

deny_reasons contains "approval missing or stale" if {
    input.tool == "release_payment"
    not approval_received(input.case.id)
}

deny_reasons contains "network origin not permitted without step-up" if {
    input.tool == "release_payment"
    not network_origin_allowed
}

deny_reasons contains "role not authorised for release" if {
    input.tool == "release_payment"
    not input.user.role in {"compliance_officer", "senior_compliance_officer"}
}

deny_reasons contains "user is not authorised for this case" if {
    input.tool == "release_payment"
    not input.case.id in input.user.case_authorisations
}

deny_reasons contains "amount exceeds officer cap" if {
    input.tool == "release_payment"
    not amount_within_cap
}

deny_reasons contains "daily release count exceeded" if {
    input.tool == "release_payment"
    over_daily_release_cap
}
