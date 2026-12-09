# 🛡️ OEM Vulnerability Scraper

### Automated Vulnerability Intelligence Collection from OEM Security Advisories

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![Domain](https://img.shields.io/badge/Domain-Cybersecurity-red)
![Category](https://img.shields.io/badge/Category-Security%20Automation-orange)
![Status](https://img.shields.io/badge/Status-Development-yellow)

## 📌 Overview

OEM Vulnerability Scraper is a Python-based cybersecurity automation tool designed to collect and extract vulnerability information from Original Equipment Manufacturer (OEM) security advisories.

The tool aims to simplify vulnerability intelligence gathering by automating the process of retrieving security advisory information and organizing relevant vulnerability details into a structured format.

It helps security researchers and IT professionals monitor publicly disclosed vulnerabilities, reduce manual information gathering, and improve vulnerability awareness.

## 🎯 Objectives

- Automate the collection of OEM security advisories.
- Extract relevant vulnerability information from web pages.
- Reduce manual vulnerability research efforts.
- Organize collected information for easier analysis.
- Support vulnerability intelligence gathering and monitoring.

## ⚙️ Key Features

- **Automated Web Scraping:** Retrieves publicly available OEM security advisory information.
- **Information Extraction:** Extracts relevant vulnerability details from collected content.
- **Structured Data:** Organizes extracted information for further processing.
- **Python Automation:** Uses Python to streamline repetitive data collection tasks.
- **Terminal Interface:** Provides command-line interaction and execution.

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Requests | HTTP requests and web content retrieval |
| BeautifulSoup | HTML parsing and information extraction |
| Colorama | Colored terminal output |
| JSON | Structured vulnerability data storage |

## 🏗️ Working Methodology

The project follows a basic vulnerability intelligence collection pipeline:

1. **Source Identification:** Identifies publicly accessible OEM security advisory pages.
2. **Data Retrieval:** Sends HTTP requests to retrieve advisory content.
3. **HTML Parsing:** Processes retrieved web pages using BeautifulSoup.
4. **Data Extraction:** Extracts relevant vulnerability information.
5. **Data Organization:** Structures collected information for further analysis.
6. **Output Generation:** Presents or stores the extracted information.

## 💻 Installation

### Prerequisites

- Python 3.x
- pip package manager
- Internet connection

### Step 1: Clone the repository

```bash
https://github.com/guhan77/OEM-VULN-SCRAPER.git
```

### Step 2: Navigate to the project directory

```bash
cd OEM-Vulnerability-Scraper
```

### Step 3: Install dependencies

```bash
pip install requests beautifulsoup4 colorama
```

### Step 4: Run the application

```bash
python main.py
```

**Note:** Replace `main.py` with your actual Python entry-point filename if it differs.

## 📊 Applications

- Vulnerability intelligence gathering.
- OEM security advisory monitoring.
- Cybersecurity research and analysis.
- Security assessment preparation.
- Vulnerability management workflows.

## 🔐 Cybersecurity Relevance

Vulnerability intelligence plays an important role in identifying publicly disclosed security weaknesses before they can be exploited.

This project demonstrates the practical application of Python automation, web scraping, information extraction, and security research techniques in vulnerability management.

## 🚀 Future Enhancements

- Integration with CVE databases.
- CVSS severity classification.
- Automated scheduled advisory monitoring.
- Database integration for historical tracking.
- Email notifications for newly discovered vulnerabilities.
- Dashboard for vulnerability visualization.
- Support for additional OEM advisory sources.

## ⚠️ Disclaimer

This project is developed for educational purposes, cybersecurity research, and authorized security monitoring.

It collects publicly available security advisory information. Users are responsible for respecting website terms of service, robots.txt policies, rate limits, and applicable laws.

This tool is intended for defensive security and vulnerability awareness, not unauthorized exploitation.

## 👨‍💻 Author

**Guhan Adithya**

Computer Science & Engineering  
Aspiring Cybersecurity Professional | Python Developer

---

⭐ If you find this project useful, consider giving the repository a star!
