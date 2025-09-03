# rl/reward_functions.py
def fusion_reward(trust, semantic, cg, task, cfg):
    trust_term = sum(cfg.w_trust[k]*trust.get(k,0) for k in cfg.w_trust)
    sem_term = sum(cfg.w_sem[k]*semantic.get(k,0) for k in cfg.w_sem)
    entail = cg.get("avg_entail", 0.0)
    return (cfg.l_trust*trust_term + cfg.l_sem*sem_term + cfg.l_entail*entail
            + cfg.l_task*task - cfg.l_viol*cg.get("violations",0.0))