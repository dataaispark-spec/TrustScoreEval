#!/bin/bash
URL="http://localhost:8000/health"

response=$(curl -s -o /dev/null -w "%{http_code}" "$URL")

if [ "$response" = "200" ]; then
    echo "✅ HaloGuard is healthy"
else
    echo "❌ HaloGuard is down (HTTP $response)"
    exit 1
fi
