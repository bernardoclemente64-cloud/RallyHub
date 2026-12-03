"""
Fill in map coordinates (lat/lng) for courts.json.

Run this ONCE on your own computer (it needs internet):
    python3 geocode.py

It looks up each court's street address with OpenStreetMap's free Nominatim
service, one address per second (their usage rule), and saves the results into
courts.json. Courts that already have coordinates are skipped, so it's safe to
run again after you add new courts.

If an address can't be found, the script tells you. Find that place in Google
Maps, right-click the pin, copy the two numbers, and paste them into courts.json
as "lat" and "lng".
"""
import json
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DATA_FILE = Path(__file__).with_name("courts.json")
URL = "https://nominatim.openstreetmap.org/search"
HEADERS = {"User-Agent": "RallyHub student project (Austin court finder)"}


def lookup(address):
    query = urllib.parse.urlencode({"q": address, "format": "json", "limit": 1, "countrycodes": "us"})
    request = urllib.request.Request(URL + "?" + query, headers=HEADERS)
    try:
        response = urllib.request.urlopen(request, timeout=20)
    except urllib.error.URLError as err:
        # Python from python.org on a Mac often has no certificate list; use the system one.
        if "CERTIFICATE_VERIFY_FAILED" not in str(err):
            raise
        response = urllib.request.urlopen(request, timeout=20,
                                          context=ssl.create_default_context(cafile="/etc/ssl/cert.pem"))
    with response:
        results = json.load(response)
    if results:
        return float(results[0]["lat"]), float(results[0]["lon"])
    return None


def simpler(address):
    """Drop suite numbers and ZIP codes, which sometimes confuse the lookup."""
    parts = [p.strip() for p in address.split(",") if not p.strip().lower().startswith(("ste", "suite", "bldg"))]
    if parts and parts[-1].split()[-1].isdigit():
        parts[-1] = parts[-1].rsplit(" ", 1)[0]
    return ", ".join(parts)


def main():
    courts = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    cache = {}
    missing = []

    for court in courts:
        if court.get("lat") is not None and court.get("lng") is not None:
            continue
        address = court["address"]
        if address in cache:
            found = cache[address]
        else:
            found = None
            for attempt in (address, simpler(address)):
                try:
                    found = lookup(attempt)
                except Exception as err:
                    print("  Network problem:", err)
                time.sleep(1.1)
                if found:
                    break
            cache[address] = found

        if found:
            court["lat"], court["lng"] = round(found[0], 6), round(found[1], 6)
            print("Found  ", court["name"])
        else:
            missing.append(court["name"])
            print("MISSING", court["name"], "-", address)

    DATA_FILE.write_text(json.dumps(courts, indent=2), encoding="utf-8")
    print("\nSaved courts.json.", len(missing), "court(s) still need coordinates.")
    for name in missing:
        print("  -", name)


if __name__ == "__main__":
    main()
