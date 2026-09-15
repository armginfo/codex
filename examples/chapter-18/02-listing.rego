# package agent.tools_test - unit tests run via 'opa test'
package agent.tools_test

import data.agent.tools

test_release_denied_outside_vpn_without_stepup if {
    not tools.allow with input as {
        "tool": "release_payment",
        "case": {"state": "review", "id": "case-1"},
        "user": {
            "id": "officer-2",
            "role": "compliance_officer",
            "case_authorisations": ["case-1"],
        },
        "args": {"amount": 5000},
        "session": {
            "network_origin": "external",
            "step_up": {"completed": false},
        },
    }
    with data.cases as {"case-1": {"handler_id": "officer-1"}}
    with data.approvals as {"case-1": {
        "granted": true,
        "granted_at_ns": time.now_ns() - 30000000000,
        "granted_by": "officer-3",
    }}
    with data.officer_caps as {"officer-2": {"daily_amount_eur": 100000, "daily_count": 10}}
    with data.officer_release_counts as {"officer-2": {}}
}

test_release_allowed_with_all_guards if {
    tools.allow with input as {
        "tool": "release_payment",
        "case": {"state": "review", "id": "case-1"},
        "user": {"id": "officer-2", "role": "senior_compliance_officer",
                 "case_authorisations": ["case-1"]},
        "args": {"amount": 5000},
        "session": {"network_origin": "corporate_vpn"},
    }
    with data.cases as {"case-1": {"handler_id": "officer-1"}}
    with data.approvals as {"case-1": {"granted": true,
        "granted_at_ns": time.now_ns() - 30000000000,
        "granted_by": "officer-3"}}
    with data.officer_caps as {"officer-2": {"daily_amount_eur": 100000, "daily_count": 10}}
    with data.officer_release_counts as {"officer-2": {}}
}

test_release_denied_wrong_state_with_reason if {
    not tools.allow with input as {
        "tool": "release_payment",
        "case": {"state": "closed", "id": "case-1"},
        "user": {"id": "officer-2", "role": "compliance_officer",
                 "case_authorisations": ["case-1"]},
        "args": {"amount": 1},
        "session": {"network_origin": "corporate_vpn"},
    }
    "tool not allowed in current case state" in tools.deny_reasons with input as {
        "tool": "release_payment", "case": {"state": "closed"}
    }
}
