# HaloGuard Pro: Technical Deep Dive

This document provides a detailed explanation of the logical design, architecture, and execution of the HaloGuard Pro system.

## 1. Core Philosophy: Determinism Over AI

The fundamental design choice of HaloGuard Pro is to **reject AI-based solutions for fact-checking** in favor of a deterministic, rule-based system. This choice was made to prioritize reliability, speed, and cost-effectiveness for production environments.

| Why Not AI/ML? | The HaloGuard Pro Approach |
| :--- | :--- |
| **Non-Deterministic**: LLM-as-judge or semantic search can produce different results for the same input and are prone to the very hallucinations they are supposed to prevent. | **100% Deterministic**: Given the same input and the same knowledge base, the output will *always* be the same. There are zero false positives for defined rules. |
| **High Cost**: Requires expensive GPU hardware and has a high cost per query. | **Extremely Low Cost**: Runs on a cheap CPU ($5/month VPS) with a per-query cost near zero. |
| **Complex**: Requires expertise in embeddings, vector databases, RAG pipelines, and model fine-tuning. | **Simple**: The logic is based on string matching. The knowledge base is a human-readable JSON file. No ML expertise is needed. |
| **Slow**: Verifying an output can take several seconds, making it unsuitable for real-time chat. | **Blazing Fast**: Verification takes only a few milliseconds, making it perfect for real-time applications. |

This approach is ideal for domains where factual accuracy is non-negotiable and "good enough" is not an option, such as in medical, legal, and financial applications.

## 2. System Architecture

The system is a monolithic FastAPI application containerized with Docker. The architecture is designed for simplicity, scalability, and ease of maintenance.

**Key Components:**

1.  **FastAPI Web Server (`main.py`)**: A lightweight Python web server that exposes the core verification logic via a REST API. It serves as the single entry point for all requests.
2.  **Knowledge Base (KB)**: A set of JSON files located in the `facts/` directory. Each file represents a specific domain (e.g., `medical.json`, `legal.json`). This separation allows for modular and domain-specific fact management without touching the application code.
3.  **Docker Environment (`Dockerfile`, `docker-compose.yml`)**: Packages the application and its dependencies into a portable container image. This ensures consistent behavior across development, testing, and production environments and simplifies deployment immensely.
4.  **Configuration (`config/settings.py`, `.env`)**: Centralized configuration management for server settings, logging, and application behavior. It loads settings from environment variables, following the 12-factor app methodology.
5.  **Testing Suite (`tests/`)**: A robust set of unit and integration tests using `pytest` and `FastAPI.TestClient` to ensure code quality, prevent regressions, and validate the behavior of the API endpoints.

## 3. Execution Flow: A Step-by-Step Breakdown

When a request hits the `/verify` endpoint, the following sequence of operations occurs:

### Step 1: Request Handling
The server receives a POST request containing the LLM `output` to be verified and an optional `prompt`.

```json
{
  "output": "Einstein died in 1950",
  "prompt": "When did Einstein die?"
}
```

### Step 2: Domain Detection (`detect_domain`)
The system first attempts to determine the conversational domain to use the correct knowledge base. This is achieved through a simple and fast keyword-matching algorithm on the user's `prompt`.

```python
# In main.py
def detect_domain(prompt: str) -> str:
    prompt_lower = prompt.lower()
    domain_map = {
        "doctor": "medical",
        "lawyer": "legal",
        # ... more keywords
    }
    for keyword, domain in domain_map.items():
        if keyword in prompt_lower:
            return domain
    return settings.DEFAULT_DOMAIN # Falls back to 'general'
```

### Step 3: Knowledge Base Loading & Caching
The corresponding JSON file for the detected domain (e.g., `facts/general.json`) is loaded from disk. To optimize performance, loaded KBs are stored in an in-memory dictionary (`KB_CACHE`) to avoid repeated file I/O for subsequent requests in the same domain.

### Step 4: Issue Detection
The core logic runs in two parallel streams to identify potential problems:

**A. Factual Error Detection (`detect_factual_errors`)**

This function iterates through each entry in the loaded knowledge base. For each entry, it checks if any of the `incorrect_patterns` are present in the LLM `output`.

-   **Logic**: A case-insensitive substring check (`pattern.lower() in output.lower()`).
-   **Output**: A list of "issue" dictionaries, each containing the `found` pattern and the `expected` correct fact from the KB.

**B. Linguistic Red Flag Detection (`detect_linguistic_red_flags`)**

This function scans the output for common markers of low-quality or non-committal LLM responses, such as:
-   **Absolute Claims**: "always", "never", "completely safe".
-   **Vague Language**: "some say", "it is believed", "possibly".

### Step 5: Auto-Correction (`generate_corrected_output`)
If any factual errors are found and marked for `auto_correct: true` in the KB, this function performs the correction.

-   **Logic**: It uses a **case-insensitive regular expression substitution** (`re.sub` with `re.IGNORECASE`). This is a crucial bug fix over a simple `string.replace()`, as it ensures that the replacement works regardless of the casing in the LLM's output, matching the case-insensitive nature of the detection logic.
-   **Example**: It reliably replaces `"Einstein died in 1950"` with the correct statement, even if the input was `"einstein died in 1950"`.

```python
# In main.py
def generate_corrected_output(...):
    # ...
    for issue in fact_issues:
        # ...
        corrected = re.sub(
            re.escape(issue["found"]),
            issue["expected"],
            corrected,
            count=1,
            flags=re.IGNORECASE
        )
    return corrected
```

### Step 6: Response Generation
Finally, the server returns a detailed JSON response containing the original output, the verified/corrected output, a list of all detected issues, and metadata about the verification process.

## 4. How to Extend and Maintain

-   **Adding New Facts**: Simply edit the relevant `facts/*.json` file and restart the container. No code changes are needed. The system is designed to be managed by content experts, not just developers.
-   **Adding a New Domain**:
    1.  Create a new `facts/your_domain.json` file following the existing structure.
    2.  (Optional) Add keywords to the `domain_map` in `main.py` to enable auto-detection for the new domain.
-   **Running Tests**: The project uses `pytest` for testing. From the `haloguard-pro` directory, simply run `pytest` to execute the full test suite.
