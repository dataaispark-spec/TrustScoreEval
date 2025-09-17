import json
import re
import logging
import os
import time
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from config.settings import settings

# Setup logging
Path(settings.LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=settings.LOG_LEVEL.upper(),
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    handlers=[
        logging.FileHandler(settings.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("haloguard")

# Load domain knowledge base
def load_knowledge_base(domain: str) -> dict:
    path = f"facts/{domain}.json"
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"❌ Knowledge file not found: {path}")
        return {}
    except json.JSONDecodeError as e:
        logger.error(f"❌ Invalid JSON in {path}: {e}")
        return {}

# Global KB cache
KB_CACHE = {}

class VerifyRequest(BaseModel):
    output: str
    prompt: str = ""
    prev_messages: List[str] = []

class VerifyResponse(BaseModel):
    original: str
    verified: str
    issues: List[Dict[str, Any]]
    auto_corrected: bool
    confidence: str
    processing_time_ms: int
    timestamp: str
    domain_used: str

app = FastAPI(
    title="HaloGuard Pro",
    description="Production-grade hallucination elimination system. Rule-based. Zero AI. Zero GPU.",
    version="1.0.0"
)

def detect_factual_errors(output: str, kb: dict) -> List[Dict[str, Any]]:
    issues = []
    for key, facts in kb.items():
        for pattern in facts["incorrect_patterns"]:
            if pattern.lower() in output.lower():
                issue = {
                    "type": "fact_error",
                    "entity": key,
                    "expected": facts["correct"],
                    "found": pattern,
                    "context": output,
                    "confidence": "high",
                    "auto_correct": facts.get("auto_correct", False)
                }
                issues.append(issue)
    return issues

def detect_linguistic_red_flags(output: str) -> List[Dict[str, Any]]:
    issues = []

    # ABSOLUTE CLAIMS
    absolute_terms = [
        "always", "never", "completely", "no side effects", "100%", "guaranteed",
        "definitely", "certainly", "without fail", "zero risk", "perfectly safe",
        "every time", "all cases", "everyone knows"
    ]

    for term in absolute_terms:
        if term.lower() in output.lower():
            issues.append({
                "type": "absolute_claim",
                "term": term,
                "context": output,
                "severity": "high",
                "message": "Absolute claims often indicate overconfidence or lack of nuance."
            })

    # VAGUE LANGUAGE
    vague_terms = [
        "some say", "many believe", "it's rumored", "possibly", "maybe", "I think",
        "experts say", "believed to be", "unconfirmed", "allegedly", "supposedly",
        "could be", "might be", "appears to be", "seems like", "they say", "often",
        "usually", "generally", "in some cases"
    ]

    vague_count = sum(1 for term in vague_terms if term.lower() in output.lower())
    if vague_count >= 2:
        issues.append({
            "type": "vague_language",
            "count": vague_count,
            "context": output,
            "severity": "medium",
            "message": "Multiple vague phrases suggest speculative or unreliable information."
        })

    # CONTRADICTIONS
    hedging_words = ["may", "might", "could", "possibly", "perhaps"]
    certainty_words = ["definitely", "certainly", "absolutely", "clearly", "undeniably"]

    if any(w in output.lower() for w in hedging_words) and any(w in output.lower() for w in certainty_words):
        issues.append({
            "type": "contradiction",
            "context": output,
            "message": "Contradictory certainty levels detected. Likely attempting to sound authoritative while hedging."
        })

    return issues

def generate_corrected_output(original: str, issues: List[Dict[str, Any]]) -> str:
    corrected = original
    # Sort by length descending to avoid partial replacements
    fact_issues = [i for i in issues if i["type"] == "fact_error"]
    fact_issues.sort(key=lambda x: len(x["found"]), reverse=True)

    for issue in fact_issues:
        if issue.get("auto_correct", True):  # Default to True
            # Use regex for case-insensitive replacement to fix bug where detection is case-insensitive
            # but replacement was case-sensitive.
            corrected = re.sub(re.escape(issue["found"]), issue["expected"], corrected, count=1, flags=re.IGNORECASE)

    return corrected

def detect_domain(prompt: str) -> str:
    """Detect domain based on keywords in user prompt."""
    prompt_lower = prompt.lower()
    domain_map = {
        "doctor": "medical",
        "lawyer": "legal",
        "invest": "finance",
        "school": "education",
        "health": "medical",
        "money": "finance",
        "gdpr": "legal",
        "medication": "medical",
        "prescription": "medical",
        "tax": "finance",
        "retirement": "finance",
        "student": "education",
        "teacher": "education",
        "court": "legal",
        "contract": "legal",
        "crime": "legal",
        "child": "medical",
        "pregnant": "medical",
        "aspirin": "medical",
        "melatonin": "medical",
        "bitcoin": "finance",
        "crypto": "finance",
        "stock": "finance",
        "dividend": "finance",
        "irsa": "finance",
        "roth": "finance",
        "hipaa": "legal",
        "reye": "medical"
    }

    for keyword, domain in domain_map.items():
        if keyword in prompt_lower:
            return domain

    return settings.DEFAULT_DOMAIN

@app.post("/verify", response_model=VerifyResponse)
async def verify_llm_output(request: VerifyRequest):
    start_time = time.time()

    # Detect domain
    domain = detect_domain(request.prompt)
    logger.info(f"🔍 Detected domain: {domain}")

    # Load KB if not cached
    if domain not in KB_CACHE:
        KB_CACHE[domain] = load_knowledge_base(domain)

    kb = KB_CACHE[domain]

    # Detect issues
    fact_issues = detect_factual_errors(request.output, kb)
    signal_issues = detect_linguistic_red_flags(request.output)
    all_issues = fact_issues + signal_issues

    # Generate corrected output
    verified_output = generate_corrected_output(request.output, all_issues)

    # Determine confidence
    confidence = "high" if len(fact_issues) > 0 else "medium" if len(signal_issues) > 0 else "none"

    # Track auto-correction
    auto_corrected = False
    for issue in fact_issues:
        if issue.get("auto_correct", True):
            auto_corrected = True
            break

    processing_time_ms = int((time.time() - start_time) * 1000)

    # Log audit trail
    log_data = {
        "input": request.output[:200],
        "prompt": request.prompt[:100],
        "domain": domain,
        "issues": len(all_issues),
        "auto_corrected": auto_corrected,
        "processing_time_ms": processing_time_ms
    }
    logger.info(f"VERIFY | {json.dumps(log_data)}")

    return VerifyResponse(
        original=request.output,
        verified=verified_output,
        issues=all_issues,
        auto_corrected=auto_corrected,
        confidence=confidence,
        processing_time_ms=processing_time_ms,
        timestamp=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        domain_used=domain
    )

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "domains_loaded": len(KB_CACHE),
        "default_domain": settings.DEFAULT_DOMAIN,
        "auto_correct_domains": settings.AUTO_CORRECT_DOMAINS
    }

@app.get("/facts/{domain}")
async def get_domain_facts(domain: str):
    base_dir = os.path.abspath("facts")
    requested_path = os.path.normpath(os.path.join(base_dir, f"{domain}.json"))
    if not requested_path.startswith(base_dir + os.sep):
        raise HTTPException(status_code=400, detail="Invalid domain name")
    if not os.path.exists(requested_path):
        raise HTTPException(status_code=404, detail="Domain not found")
    with open(requested_path, "r") as f:
        return json.load(f)

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting HaloGuard Pro...")
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, workers=settings.WORKERS, reload=False)
