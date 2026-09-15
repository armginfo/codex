package agent.policy

# Run with the generated policy:
# opa test /tmp/generated_agent_policy.rego generated_policy_test.rego

test_contract_allows_known_tool_and_state if {
    contract_allows with input as {"tool": "search_cases", "case": {"state": "review"}}
}

test_contract_denies_unknown_tool if {
    not contract_allows with input as {"tool": "delete_case", "case": {"state": "review"}}
}

test_contract_denies_unknown_state if {
    not contract_allows with input as {"tool": "search_cases", "case": {"state": "closed"}}
}
