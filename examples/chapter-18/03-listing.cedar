// Allow release_payment under the same conditions as the Rego version
permit (
    principal,
    action == Action::"call_release_payment",
    resource is Case
)
when {
    (principal in Role::"compliance_officer" ||
     principal in Role::"senior_compliance_officer") &&
    resource.state == "review" &&
    principal in resource.authorised_officers &&
    resource.handler != principal &&
    context.approval.granted == true &&
    context.approval.granted_at_ms >= context.now_ms - 60000 &&
    context.approval.granted_by != resource.handler &&
    context.args.amount <= principal.daily_amount_cap_eur &&
    context.daily_release_count < principal.daily_release_count_cap &&
    (context.session.network_origin == "corporate_vpn" ||
     (context.session.step_up_completed == true &&
      context.session.step_up_at_ms >= context.now_ms - 300000))
};

forbid (
    principal,
    action,
    resource
)
when {
    context.tier >= 3 &&
    context.session.network_origin != "corporate_vpn" &&
    !(context.session.step_up_completed == true &&
      context.session.step_up_at_ms >= context.now_ms - 300000)
};
