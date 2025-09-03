# core/fusion/fusion_engine.py
from typing import Dict, Any
from .decisions import decide

def fuse(trust: Dict[str, float], semantic: Dict[str, float],
         claim_summary: Dict[str, Any], ctx: Dict[str, Any],
         weights: Dict[str, Dict[str, float]]) -> Dict[str, Any]:
    trust_term = sum(weights["trust"].get(k, 0.0)*trust.get(k, 0.0)
                     for k in weights["trust"])
    sem_term = sum(weights["semantic"].get(k, 0.0)*semantic.get(k, 0.0)
                   for k in weights["semantic"])
    entail_term = claim_summary.get("avg_entail", 0.0)
    viol = claim_summary.get("violations", 0.0)

    fusion_score = (ctx["lambda_trust"]*trust_term
                    + ctx["lambda_semantic"]*sem_term
                    + ctx["lambda_entail"]*entail_term
                    - ctx["lambda_viol"]*viol)

    decision = decide(fusion_score, trust, semantic, claim_summary, ctx)
    return {"fusion_score": fusion_score, **decision}