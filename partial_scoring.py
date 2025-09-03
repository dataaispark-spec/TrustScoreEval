# core/streaming/partial_scoring.py
def process_window(buffer, context, memory, risk, weights, policy_ctx):
    T = trust_scores(buffer, context)                 # plugins/opentrust/*
    S = wfgy_partial(buffer, context, memory)         # plugins/wfgy/*
    CG = claimgraph_update(buffer, context)           # core/claimgraph/*
    summary = {"avg_entail": avg_entail(CG), "violations": violations(CG),
               "flags": S.get("flags", []), "missing_claims": CG.get("missing")}
    return fuse(T, S["semantic"], summary, policy_ctx, weights)