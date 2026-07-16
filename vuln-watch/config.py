"""
config.py
---------
All the "settings" for the project live here. As a beginner, this is the
ONLY file you should need to edit to add/remove OEM vendors.

IT_OEMS  -> normal IT hardware/software vendors
OT_OEMS  -> Operational Technology / Industrial Control System vendors
            (PLCs, SCADA, HMIs, industrial switches, etc.)

The "keyword" is what gets sent to the NVD API's keywordSearch parameter,
so keep it as the vendor's common product/company name.
"""

IT_OEMS = [
    "Cisco",
    "Microsoft",
    "Fortinet",
    "Palo Alto Networks",
    "VMware",
    "Juniper Networks",
    "Citrix",
    "Dell",
    "HPE",
]

OT_OEMS = [
    "Siemens",
    "Schneider Electric",
    "Rockwell Automation",
    "ABB",
    "Honeywell",
    "Mitsubishi Electric",
    "Emerson",
    "Yokogawa",
]

# Only these severities are considered "in scope" for this project
SEVERITIES = ["CRITICAL", "HIGH"]

# How far back (in days) to search for newly published CVEs.
# NVD allows a maximum 120-day window per request.
LOOKBACK_DAYS = 30

# ---- API endpoints (official, public, no scraping of raw HTML needed) ----
NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
CISA_KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"

# Optional: get a free NVD API key at https://nvd.nist.gov/developers/request-an-api-key
# Without a key: 5 requests / 30 seconds. With a key: 50 requests / 30 seconds.
# Put your key in a .env file (see README) — never hard-code it here or commit it.
NVD_API_KEY = None  # loaded from environment at runtime, see scraper.py

OUTPUT_FILE = "data/vulnerabilities.json"
