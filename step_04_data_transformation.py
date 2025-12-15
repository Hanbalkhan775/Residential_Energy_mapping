"""
EPC Project – Step 4: Data Cleaning & Transformation
---------------------------------------------------
• Load raw EPC JSON
• Extract required fields
• Filter E, F, G ratings
• Remove duplicates
• Save cleaned data
"""

import json
import os
from datetime import datetime

# --------------------------------------------------
# 1. LOAD LATEST EPC FILE
# --------------------------------------------------

files = sorted([f for f in os.listdir('.') if f.startswith('epc_data_') and f.endswith('.json')])

if not files:
    raise FileNotFoundError("No EPC data file found. Run Step 3 first.")

input_file = files[-1]
print(f"Using input file: {input_file}")

with open(input_file, 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

print(f"Loaded {len(raw_data)} records")

# --------------------------------------------------
# 2. HELPER FUNCTIONS
# --------------------------------------------------

def build_address(r):
    parts = [r.get(k, '') for k in ['address1', 'address2', 'address3', 'posttown']]
    return ', '.join(p.strip() for p in parts if p)

def transform(r):
    return {
        "record_id": r.get("lmk-key"),
        "postcode": r.get("postcode"),
        "address": build_address(r),
        "epc_rating": r.get("current-energy-rating"),
        "energy_score_current": r.get("current-energy-efficiency"),
        "energy_score_potential": r.get("potential-energy-efficiency"),
        "property_type": r.get("property-type"),
        "construction_age": r.get("construction-age-band"),
        "inspection_date": r.get("inspection-date"),
        "latitude": None,
        "longitude": None
    }

# --------------------------------------------------
# 3. TRANSFORM + FILTER EFG
# --------------------------------------------------

cleaned = [transform(r) for r in raw_data if r.get("current-energy-rating") in ["C","D","E", "F", "G"]]
print(f"After rating filter: {len(cleaned)} records")

# --------------------------------------------------
# 4. REMOVE DUPLICATES
# --------------------------------------------------

unique = {}
for r in cleaned:
    unique[r["record_id"]] = r

final_data = list(unique.values())
print(f"After deduplication: {len(final_data)} records")

# --------------------------------------------------
# 5. MISSING DATA CHECK
# --------------------------------------------------

fields = final_data[0].keys()
print("\nMissing values:")
for f in fields:
    missing = sum(1 for r in final_data if not r.get(f))
    if missing:
        print(f"  {f}: {missing}")

# --------------------------------------------------
# 6. SAVE CLEAN DATA
# --------------------------------------------------

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_file = f"epc_cleaned_LU4_{timestamp}.json"

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(final_data, f, indent=2, ensure_ascii=False)

print(f"\nSaved {len(final_data)} cleaned records → {output_file}")
print("Step 4 complete ✅")
