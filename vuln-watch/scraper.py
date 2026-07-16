"""
scraper.py
----------
This is the "engine" of the project.

It pulls Critical/High severity vulnerability data for a list of OEMs from
two OFFICIAL, PUBLIC, structured data sources:

1. NVD (National Vulnerability Database) REST API 2.0
   https://services.nvd.nist.gov/rest/json/cves/2.0
   -> the authoritative, free, no-signup-required CVE database.

2. CISA KEV (Known Exploited Vulnerabilities) catalog, JSON feed
   https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
   -> tells us which of those CVEs are CONFIRMED being exploited in the wild.
      Very important for OT/ICS equipment risk prioritization.

Why not raw HTML scraping of every OEM website?
   Every vendor's advisory page has a different layout, changes without
   notice, and many block bots. The NVD + CISA KEV APIs already aggregate
   this data in a stable, machine-readable JSON format, which is far more
   reliable for a real project. This is the same approach professional
   vulnerability management tools use under the hood.

Run this file directly to test it standalone:
    python scraper.py
"""

import os
import json
import time
import datetime
import requests

import config

# ---------------------------------------------------------------------
# Helper: load API key from environment (optional, speeds up NVD calls)
# ---------------------------------------------------------------------
def get_nvd_api_key():
    return os.environ.get("NVD_API_KEY", config.NVD_API_KEY)


# ---------------------------------------------------------------------
# 1. Fetch CVEs for a single vendor + severity from the NVD API
# ---------------------------------------------------------------------
def fetch_nvd_for_vendor(vendor, severity, days=config.LOOKBACK_DAYS):
    end = datetime.datetime.utcnow()
    start = end - datetime.timedelta(days=days)

    params = {
        "keywordSearch": vendor,
        "cvssV3Severity": severity,
        "pubStartDate": start.strftime("%Y-%m-%dT00:00:00.000"),
        "pubEndDate": end.strftime("%Y-%m-%dT23:59:59.999"),
        "resultsPerPage": 50,
    }

    headers = {}
    api_key = get_nvd_api_key()
    if api_key:
        headers["apiKey"] = api_key

    try:
        resp = requests.get(config.NVD_API_URL, params=params, headers=headers, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        print(f"  [!] NVD request failed for {vendor} ({severity}): {exc}")
        return []

    data = resp.json()
    results = []

    for item in data.get("vulnerabilities", []):
        cve = item.get("cve", {})
        cve_id = cve.get("id", "UNKNOWN")

        # description (English)
        description = ""
        for d in cve.get("descriptions", []):
            if d.get("lang") == "en":
                description = d.get("value", "")
                break

        # CVSS v3 score (prefer v3.1, fall back to v3.0)
        score = None
        metrics = cve.get("metrics", {})
        for key in ("cvssMetricV31", "cvssMetricV30"):
            if key in metrics and metrics[key]:
                score = metrics[key][0]["cvssData"]["baseScore"]
                break

        results.append({
            "cve_id": cve_id,
            "vendor": vendor,
            "severity": severity,
            "cvss_score": score,
            "published": cve.get("published", ""),
            "description": description,
            "url": f"https://nvd.nist.gov/vuln/detail/{cve_id}",
            "exploited_in_wild": False,  # filled in later by cross-referencing KEV
        })

    return results


# ---------------------------------------------------------------------
# 2. Fetch the CISA Known Exploited Vulnerabilities catalog
# ---------------------------------------------------------------------
def fetch_kev_catalog():
    try:
        resp = requests.get(config.CISA_KEV_URL, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return {entry["cveID"] for entry in data.get("vulnerabilities", [])}
    except requests.RequestException as exc:
        print(f"  [!] Could not fetch CISA KEV catalog: {exc}")
        return set()


# ---------------------------------------------------------------------
# 3. Orchestrate the full scan across all configured OEMs
# ---------------------------------------------------------------------
def run_scan():
    all_vendors = [("IT", v) for v in config.IT_OEMS] + [("OT", v) for v in config.OT_OEMS]
    api_key = get_nvd_api_key()
    # Without an API key NVD allows only 5 requests per 30 seconds.
    delay = 1.0 if api_key else 6.5

    print(f"Starting scan of {len(all_vendors)} OEMs "
          f"({'with' if api_key else 'without'} NVD API key, delay={delay}s)...")

    collected = {}  # cve_id -> record, used to de-duplicate

    for category, vendor in all_vendors:
        for severity in config.SEVERITIES:
            print(f"  -> {vendor} [{severity}]")
            records = fetch_nvd_for_vendor(vendor, severity)
            for r in records:
                r["category"] = category
                # if the same CVE was already found for another vendor keyword,
                # keep the first one (avoids duplicate rows)
                collected.setdefault(r["cve_id"], r)
            time.sleep(delay)

    print("Cross-referencing against CISA Known Exploited Vulnerabilities catalog...")
    kev_ids = fetch_kev_catalog()
    for cve_id, record in collected.items():
        if cve_id in kev_ids:
            record["exploited_in_wild"] = True

    final_list = sorted(
        collected.values(),
        key=lambda r: (r["exploited_in_wild"], r["published"]),
        reverse=True,
    )

    output = {
        "generated_at": datetime.datetime.utcnow().isoformat() + "Z",
        "total_results": len(final_list),
        "vulnerabilities": final_list,
    }

    os.makedirs(os.path.dirname(config.OUTPUT_FILE), exist_ok=True)
    with open(config.OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"Done. {len(final_list)} unique Critical/High CVEs saved to {config.OUTPUT_FILE}")
    return output


if __name__ == "__main__":
    run_scan()
