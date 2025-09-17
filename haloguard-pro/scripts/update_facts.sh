#!/bin/bash
echo "🔄 Updating knowledge bases..."

for file in facts/*.json; do
    if [[ -f "$file" ]]; then
        echo "✅ Validating $file..."
        python3 -c "
import json
try:
    with open('$file', 'r') as f:
        json.load(f)
    print('✓ OK')
except Exception as e:
    print('✗ ERROR:', e)
    exit(1)
"
    fi
done

echo "🎉 All facts validated!"
