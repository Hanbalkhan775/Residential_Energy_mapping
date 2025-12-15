import requests
import base64
import json
import time
from datetime import datetime
import os

print("="*50)
print("EPC DATA COLLECTION - SIMPLE VERSION")
print("="*50)

# -------------------------------------------------------
# CONFIGURATION (EDIT THESE)
# -------------------------------------------------------
EMAIL = os.getenv("EPC_EMAIL")
API_KEY = os.getenv("EPC_API_KEY")

if not EMAIL or not API_KEY:
    raise ValueError("❌ Missing EPC credentials. Set environment variables.")           


POSTCODE_PREFIX = "LU4"
RATINGS = ["E", "F", "G"]
MAX_PER_RATING = 100

if EMAIL.startswith("your") or API_KEY.startswith("your"):
    print("\n⚠️  Please update EMAIL and API_KEY before running.")
    exit()

# -------------------------------------------------------
# AUTH TOKEN
# -------------------------------------------------------
def get_token(email, api_key):
    return base64.b64encode(f"{email}:{api_key}".encode()).decode()

auth = get_token(EMAIL, API_KEY)


# -------------------------------------------------------
# FETCH ONE PAGE
# -------------------------------------------------------
def fetch_page(auth, postcode, rating, size=50, search_after=None):

    url = "https://epc.opendatacommunities.org/api/v1/domestic/search"

    headers = {
        "Authorization": f"Basic {auth}",
        "Accept": "application/json",
    }

    params = {
        "postcode": postcode,                     # ❌ NO wildcard
        "current-energy-rating": rating.lower(),  # same as Step 2
        "size": size
    }

    if search_after:
        params["search-after"] = search_after

    r = requests.get(url, headers=headers, params=params)

    print("Status:", r.status_code)

    if r.status_code != 200:
        print("Error:", r.text[:200])
        return [], None

    data = r.json()
    rows = data.get("rows", [])
    next_page = r.headers.get("X-Next-Search-After")

    return rows, next_page





# -------------------------------------------------------
# FETCH ALL DATA FOR ONE RATING
# -------------------------------------------------------
def fetch_rating(auth, postcode, rating, limit):

    print(f"\nFetching rating {rating}...")

    collected = []
    next_token = None

    while len(collected) < limit:

        needed = limit - len(collected)
        page_size = min(100, needed)

        data, next_token = fetch_page(auth, postcode, rating, size=page_size, search_after=next_token)

        if not data:        # no more results
            break

        collected.extend(data)
        print(f"   Total collected: {len(collected)}")

        if not next_token:  # no more pages
            break

        time.sleep(0.3)

    return collected

# -------------------------------------------------------
# MAIN COLLECTION
# -------------------------------------------------------
all_properties = []

for rating in RATINGS:
    props = fetch_rating(auth, POSTCODE_PREFIX, rating, MAX_PER_RATING)
    all_properties.extend(props)

print("\n" + "="*50)
print(f"TOTAL PROPERTIES: {len(all_properties)}")
print("="*50)

# -------------------------------------------------------
# Save to JSON
# -------------------------------------------------------
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"epc_data_{POSTCODE_PREFIX}_{timestamp}.json"

with open(filename, "w", encoding='utf-8') as f:
    json.dump(all_properties, f, indent=2)

size_mb = os.path.getsize(filename) / (1024 * 1024)

print(f"\nSaved to: {filename}")
print(f"File size: {size_mb:.2f} MB")

# # -------------------------------------------------------
# # Show a sample
# # -------------------------------------------------------
if all_properties:
    first = all_properties[0]
    print("\nSample Property:")
    print(f"  Address: {first.get('address1')}")
    print(f"  Postcode: {first.get('postcode')}")
    print(f"  Rating: {first.get('current-energy-rating')}")
    print(f"  Efficiency: {first.get('current-energy-efficiency')}")

print("\nStep 3 complete! 👍")
print("Say:  Ready for Step 4")
