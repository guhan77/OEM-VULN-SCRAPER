# OEM Vuln Watch

A local web dashboard that tracks **Critical** and **High** severity
vulnerabilities for a configurable list of IT and OT (industrial/ICS) OEM
equipment vendors — Cisco, Microsoft, Siemens, Schneider Electric, Rockwell
Automation, and more.

It pulls data from two **official, public, structured** sources instead of
scraping messy HTML:

| Source | What it gives us |
|---|---|
| [NVD REST API 2.0](https://nvd.nist.gov/developers/vulnerabilities) | The authoritative CVE database — free, no signup required |
| [CISA Known Exploited Vulnerabilities (KEV) catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | Flags which CVEs are **confirmed being exploited in the wild** right now |

> Note: CISA retired its RSS feeds in May 2025, so this project uses their
> current JSON data feeds instead — which are actually more reliable for a
> script to consume.

The results are shown in a local dashboard at `http://127.0.0.1:5000`.

---

## 1. What you need installed first

1. **Python 3.10+** — check with `python --version` in a terminal.
   Get it from [python.org](https://www.python.org/downloads/) if missing.
   On the Windows installer, tick **"Add Python to PATH"**.
2. **VS Code** — [code.visualstudio.com](https://code.visualstudio.com/)
3. In VS Code, install the **Python extension** (by Microsoft):
   Extensions icon (left sidebar, looks like 4 squares) → search "Python" → Install.
4. **Git** — [git-scm.com](https://git-scm.com/downloads) (needed for step 5, GitHub).

---

## 2. Open the project in VS Code

1. Unzip the project folder you downloaded (`vuln-watch/`) somewhere easy to
   find, e.g. `Documents/vuln-watch`.
2. Open VS Code → `File > Open Folder…` → select that `vuln-watch` folder.
3. Open a terminal **inside VS Code**: `Terminal > New Terminal` (or `` Ctrl+` ``).
   Everything below is typed into that terminal.

---

## 3. Create a virtual environment (keeps dependencies isolated)

```bash
# Create it
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate
```

You'll know it worked because your terminal prompt now starts with `(venv)`.

VS Code may also pop up a notification "Select a Python Interpreter" —
click it and choose the one inside `venv`.

---

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

This installs Flask (the web server) and Requests (for calling the APIs).

---

## 5. (Optional but recommended) Get a free NVD API key

Without a key, NVD limits you to 5 requests/30 seconds, so a full scan across
all configured vendors takes a couple of minutes. With a free key, it's 10x
faster (50 requests/30 seconds).

1. Request one here: https://nvd.nist.gov/developers/request-an-api-key
   (arrives by email, usually within minutes)
2. In the project folder, copy `.env.example` to a new file named `.env`
3. Paste your key in: `NVD_API_KEY=your-key-here`
4. Before running the app, load it into your terminal session:

```bash
# Windows (PowerShell):
$env:NVD_API_KEY="your-key-here"
# macOS/Linux:
export NVD_API_KEY="your-key-here"
```

If you skip this step entirely, the project still works fine — it'll just
take a bit longer per scan.

---

## 6. Run the project

```bash
python app.py
```

You should see something like:

```
 * Running on http://127.0.0.1:5000
```

Open that URL in your browser. You'll see the dashboard with an empty table
and a **"Run Scan"** button.

Click **Run Scan**. The backend will:
1. Query the NVD API for every vendor in `config.py`, for Critical and High
   severities, published in the last 30 days
2. Query the CISA KEV catalog
3. Merge, de-duplicate, and mark any CVE that's confirmed being actively
   exploited
4. Save everything to `data/vulnerabilities.json`
5. Send it to the browser, which renders the table

This takes 1–3 minutes on the free tier — that's expected, it's the NVD
API's rate limit, not a bug.

---

## 7. Customize it

Everything you'll want to change as a beginner lives in **`config.py`**:

- `IT_OEMS` / `OT_OEMS` — add or remove vendor names
- `SEVERITIES` — currently `["CRITICAL", "HIGH"]`
- `LOOKBACK_DAYS` — how many days back to search (max 120, NVD's own limit)

No other file needs to change for basic customization.

---

## 8. Project structure

```
vuln-watch/
├── app.py              # Flask server — routes: "/" and the two /api/... endpoints
├── scraper.py           # Fetches + merges data from NVD API and CISA KEV
├── config.py             # Vendor lists and settings — edit this one
├── requirements.txt
├── .env.example          # Copy to .env for your optional NVD API key
├── templates/
│   └── index.html        # The dashboard page
├── static/
│   ├── style.css
│   └── script.js          # Talks to the Flask API, renders the table
└── data/
    └── vulnerabilities.json  # Generated after your first scan
```

---

## 9. Push it to GitHub

1. On [github.com](https://github.com), click the **+** icon (top right) →
   **New repository**. Name it e.g. `oem-vuln-watch`. Leave it empty
   (don't add a README/gitignore there — you already have them). Click
   **Create repository**.
2. Back in the VS Code terminal (inside the `vuln-watch` folder):

```bash
git init
git add .
git commit -m "Initial commit: OEM vulnerability tracker"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/oem-vuln-watch.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your actual GitHub username. GitHub may ask you
to sign in — follow the browser prompt it gives you.

3. Refresh your GitHub repo page — your code is now live there. The
   `.gitignore` file makes sure your virtual environment, `.env` secrets,
   and generated scan data are **not** uploaded.

**From then on**, whenever you make changes:

```bash
git add .
git commit -m "describe what you changed"
git push
```

### VS Code's built-in Git UI (alternative to typing commands)

Click the Source Control icon in the left sidebar (looks like a branching
line) — you can stage, commit, and push with buttons instead of typing git
commands, if you prefer.

---

## 10. Good practice / scope notes (worth mentioning in your report)

- This tool only ever talks to **official public APIs** (NVD, CISA) — it
  never logs into anything, never bypasses authentication, and never touches
  a target system. That keeps it squarely in "vulnerability intelligence
  gathering," not "scanning/attacking."
- Respect NVD's rate limits (built into `scraper.py` via `time.sleep`) so
  you don't get temporarily blocked.
- If you extend this later to pull directly from individual OEM advisory
  pages (e.g. Siemens ProductCERT, Schneider Electric's security notifications),
  check each vendor's `robots.txt` and terms of use first, and add a delay
  between requests — the same courtesy this project already shows NVD/CISA.
