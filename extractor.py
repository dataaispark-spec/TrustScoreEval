# core/claimgraph/extractor.py
def extract_claims(text: str):
    # returns [{"id":"c1","text":"...","confidence":0.85,"time_ref":2019}, ...]
    ...

# core/claimgraph/aligner.py
def align_to_sources(claims, sources):
    # map claims to sources; compute similarity, timestamp agreement
    # returns {"edges":[...], "missing_claims":[...], "coverage_score":0..1}
    ...

# core/claimgraph/entailment.py
def score_entailment(claims, sources):
    # return edges: [{"from":"c1","to":"s2","type":"entails","score":0.91}, ...]
    ...