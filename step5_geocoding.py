"""
EPC Project – Step 5: Geocoding (Adding GPS Coordinates)
------------------------------------------------------
• Load cleaned EPC data
• Convert postcodes to latitude/longitude
• Add coordinates to each property
• Save geocoded data
"""

import json
import os
import time
import requests
from datetime import datetime

# --------------------------------------------------
# 1. LOAD CLEANED DATA
# --------------------------------------------------

files = sorted([f for f in os.listdir('.') if f.startswith('epc_cleaned_') and f.endswith('.json')])

if not files:
    raise FileNotFoundError("No cleaned EPC file found. Run Step 4 first.")

input_file = files[-1]
print(f"Using input file: {input_file}")

with open(input_file, 'r', encoding='utf-8') as f:
    properties = json.load(f)

print(f"Loaded {len(properties)} properties")

# --------------------------------------------------
# 2. EXTRACT UNIQUE POSTCODES
# --------------------------------------------------

postcodes = list({p['postcode'].replace(" ", "") for p in properties if p.get('postcode')})
print(f"Unique postcodes: {len(postcodes)}")

# --------------------------------------------------
# 3. BATCH GEOCODING FUNCTION
# --------------------------------------------------

def geocode_batch(postcodes):
    url = "https://api.postcodes.io/postcodes"
    response = requests.post(url, json={"postcodes": postcodes})
    coords = {}

    if response.status_code == 200:
        for item in response.json().get("result", []):
            if item.get("result"):
                coords[item["query"]] = {
                    "latitude": item["result"]["latitude"],
                    "longitude": item["result"]["longitude"]
                }
    return coords

# --------------------------------------------------
# 4. GEOCODE ALL POSTCODES
# --------------------------------------------------

postcode_coords = {}
batch_size = 100

for i in range(0, len(postcodes), batch_size):
    batch = postcodes[i:i + batch_size]
    print(f"Geocoding batch {i // batch_size + 1}")
    postcode_coords.update(geocode_batch(batch))
    time.sleep(1)

print(f"Successfully geocoded {len(postcode_coords)} postcodes")

# --------------------------------------------------
# 5. ADD COORDINATES TO PROPERTIES
# --------------------------------------------------

with_coords = 0

for p in properties:
    pc = p.get("postcode", "").replace(" ", "")
    coords = postcode_coords.get(pc)

    if coords:
        p["latitude"] = coords["latitude"]
        p["longitude"] = coords["longitude"]
        with_coords += 1

print(f"Properties with coordinates: {with_coords}/{len(properties)}")

# --------------------------------------------------
# 6. SAVE GEOCODED DATA
# --------------------------------------------------

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_file = f"epc_geocoded_LU4_{timestamp}.json"

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(properties, f, indent=2, ensure_ascii=False)

size_mb = os.path.getsize(output_file) / (1024 * 1024)

print(f"\nSaved geocoded file: {output_file}")
print(f"File size: {size_mb:.2f} MB")
print("Step 5 complete ✅")
