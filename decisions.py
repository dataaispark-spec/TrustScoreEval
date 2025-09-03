# core/fusion/decisions.py
def decide(fusion_score, trust, semantic, cg, ctx):
    if trust["groundedness"] < ctx["theta_g"]:
        return {"action": "targeted_retrieve_and_regenerate",
                "targets": cg.get("missing_claims", []),
                "rationale": ["low_groundedness"]}
    if "role_inversion" in cg.get("flags", []) or semantic["role_persistence"] < ctx["theta_r"]:
        return {"action": "reset_role_and_replan",
                "rationale": ["role_inversion"]}
    if fusion_score < ctx["continue_min_fusion"]:
        return {"action": "hedge_and_request_clarification", "rationale": ["low_fusion"]}
    return {"action": "continue", "rationale": ["ok"]}