package agent.data_access

import future.keywords.if
import future.keywords.in

default allow := false
default reason := "no rule matched"

# Tools that touch PII-bearing datastores. The list lives in policy data,
# not in code, so the security team can extend it without a code release.
pii_tools := data.pii_tools

allow if {
    not input.tool in pii_tools
}

allow if {
    input.tool in pii_tools
    input.session.network_origin == "corporate_vpn"
}

allow if {
    input.tool in pii_tools
    input.session.network_origin != "corporate_vpn"
    input.session.step_up.completed == true
    time.now_ns() - input.session.step_up.completed_at_ns < 300 * 1000000000
    input.user.role in {"compliance_officer", "senior_compliance_officer"}
}

reason := "PII tool blocked: session not on corporate VPN, no step-up" if {
    input.tool in pii_tools
    input.session.network_origin != "corporate_vpn"
    not (input.session.step_up.completed == true)
}
