# core/policy/hrm_policy_engine.py
import yaml, operator

OPS = {"<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge}

def load_policy(path: str):
    with open(path) as f: return yaml.safe_load(f)

def eval_rule(rule, signals):
    expr = rule["when"]  # e.g., "groundedness < 0.65"
    key, op, val = expr.split()
    return OPS[op](signals[key], float(val))

def apply_policy(policy, signals, context):
    for rule in policy.get("rules", []):
        if eval_rule(rule, signals | context):
            return {"action": rule["do"], "policy_version": policy["version"]}
    return {"action": ["continue"], "policy_version": policy["version"]}