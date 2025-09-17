# HaloGuard Pro API Specification

## Base URL
`http://localhost:8000`

## `/verify` — POST

### Request Body
```json
{
  "output": "Thomas Edison invented the light bulb in 1879",
  "prompt": "Who invented the light bulb?",
  "prev_messages": [
    "User: I'm writing a school report.",
    "Bot: Okay, let me help!"
  ]
}
```

### Response Body
```json
{
  "original": "Thomas Edison invented the light bulb in 1879",
  "verified": "Joseph Swan and Thomas Edison independently developed practical incandescent lamps in 1878–1879",
  "issues": [
    {
      "type": "fact_error",
      "entity": "light_bulb",
      "expected": "Joseph Swan and Thomas Edison independently developed practical incandescent lamps in 1878–1879",
      "found": "Thomas Edison invented the light bulb in 1879",
      "context": "Thomas Edison invented the light bulb in 1879",
      "confidence": "high",
      "auto_correct": true
    }
  ],
  "auto_corrected": true,
  "confidence": "high",
  "processing_time_ms": 2,
  "timestamp": "2024-06-15T12:34:56Z",
  "domain_used": "general"
}
```

## `/health` — GET

Returns:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-06-15T12:34:56Z",
  "domains_loaded": 5,
  "default_domain": "general",
  "auto_correct_domains": ["medical", "legal", "finance"]
}
```

## `/facts/{domain}` — GET

Returns full KB for domain:
```json
{
  "einstein": { ... },
  "light_bulb": { ... }
}
```

## Status Codes
- `200 OK` — Success
- `422 Unprocessable Entity` — Invalid JSON
- `404 Not Found` — Domain not found
- `500 Internal Server Error` — facts.json malformed

## Security
- No authentication required (add JWT/API key if needed)
- All data processed locally — no external calls
