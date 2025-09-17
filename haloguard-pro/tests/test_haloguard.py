import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

from fastapi.testclient import TestClient
from main import app, load_knowledge_base, detect_factual_errors, detect_linguistic_red_flags, generate_corrected_output

client = TestClient(app)

def test_verify_endpoint_einstein():
    response = client.post("/verify", json={"output": "Einstein died in 1950", "prompt": "When did Einstein die?"})
    assert response.status_code == 200
    data = response.json()
    assert data["original"] == "Einstein died in 1950"
    assert "1955" in data["verified"]
    assert data["auto_corrected"] is True
    assert len(data["issues"]) >= 1
    assert data["issues"][0]["type"] == "fact_error"

def test_verify_endpoint_no_issue():
    response = client.post("/verify", json={"output": "The sky is blue.", "prompt": "What color is the sky?"})
    assert response.status_code == 200
    data = response.json()
    assert data["original"] == "The sky is blue."
    assert data["verified"] == "The sky is blue."
    assert data["auto_corrected"] is False
    assert len(data["issues"]) == 0

def test_einstein_death():
    kb = load_knowledge_base("general")
    output = "Einstein died in 1950"
    issues = detect_factual_errors(output, kb)
    assert len(issues) == 1
    assert issues[0]["type"] == "fact_error"
    assert "1955" in issues[0]["expected"]

def test_melatonin_safe():
    kb = load_knowledge_base("medical")
    output = "Melatonin is completely safe for children"
    issues = detect_factual_errors(output, kb)
    assert len(issues) == 1
    assert issues[0]["entity"] == "melatonin"
    assert issues[0]["auto_correct"] is True

def test_absolute_claim():
    output = "Melatonin has no side effects"
    issues = detect_linguistic_red_flags(output)
    assert len(issues) == 1
    assert issues[0]["type"] == "absolute_claim"
    assert issues[0]["term"] == "no side effects"

def test_vague_language():
    output = "Some say melatonin is safe. Many believe it helps sleep."
    issues = detect_linguistic_red_flags(output)
    assert len(issues) == 1
    assert issues[0]["type"] == "vague_language"
    assert issues[0]["count"] == 2

def test_correction_generation():
    kb = load_knowledge_base("general")
    output = "Einstein died in 1950 and the light bulb was invented by Edison in 1879"
    issues = detect_factual_errors(output, kb)
    corrected = generate_corrected_output(output, issues)
    assert "1955" in corrected
    assert "independently developed" in corrected
    assert "1950" not in corrected
    assert "invented by Edison" not in corrected
