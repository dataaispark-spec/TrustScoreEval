# plugins/wfgy/semantic_audit.py
def audit(prompt, context, response, memory=None):
    segs = segment(response)
    tau = temporal_coherence(segs, context, memory)     # 0..1
    rho = role_persistence(prompt, segs, memory)        # 0..1
    nu  = narrative_integrity(prompt, segs)             # 0..1
    td  = topic_divergence(prompt, response)            # 0..1 (lower better)
    flags = []
    if rho < 0.70: flags.append("role_inversion")
    if tau < 0.70: flags.append("timeline_conflict")
    return {
      "semantic": {"temporal_coherence": tau, "role_persistence": rho,
                   "narrative_integrity": nu, "topic_divergence": td},
      "flags": flags,
      "trace": {"segments": segs}
    }