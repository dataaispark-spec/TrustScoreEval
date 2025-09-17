import json
import os
import sys

# Add project root to path to allow importing main
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

FACTS_DIR = "facts"

def test_all_fact_files_are_valid_json():
    """
    Scans the facts/ directory and asserts that every .json file
    can be successfully loaded as JSON.
    """
    fact_files = [f for f in os.listdir(FACTS_DIR) if f.endswith(".json")]
    assert len(fact_files) > 0, "No fact files found in facts/ directory"

    for filename in fact_files:
        filepath = os.path.join(FACTS_DIR, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                json.load(f)
        except json.JSONDecodeError as e:
            assert False, f"Invalid JSON in {filepath}: {e}"
        except Exception as e:
            assert False, f"Error reading {filepath}: {e}"

if __name__ == "__main__":
    test_all_fact_files_are_valid_json()
    print("✅ All fact files are valid JSON.")
