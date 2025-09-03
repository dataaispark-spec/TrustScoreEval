# rl/gspo_objective.py
def seq_ratio(pi_theta, pi_old, x, y):
    logp = pi_theta.log_prob(x, y)
    logp_old = pi_old.log_prob(x, y)
    return float(np.exp((logp - logp_old) / max(1, len(y))))