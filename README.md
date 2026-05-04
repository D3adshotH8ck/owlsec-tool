# 🦉 OwlSec Multi-Tool v1.3

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows-lightgrey)
![Security](https://img.shields.io/badge/Security-Recon-red)

A lightweight, terminal-based reconnaissance suite designed specifically for the **OwlSec** community. This tool streamlines the initial phase of a bug bounty or penetration test by combining local system environment "fetch" stats with essential network discovery modules.

![OwlSec Tool Preview](tool.PNG)

---

## 🚀 Features & Capabilities

### 🖥️ System Information (Fetch)

Displays a comprehensive overview of the local testing environment:

- **Identity:** Current User & Hostname.
- **OS Details:** Operating System name and Kernel Version.
- **Performance:** Real-time RAM usage (Used vs. Total).
- **Network:** Local IP Address for internal network awareness.
- **Environment:** System Uptime and the active Shell (Bash/Zsh/PowerShell).

### 🔍 WHOIS Lookup

Passive reconnaissance tool to extract registration data from global WHOIS servers:

- **Domain Ownership:** Registrar name and Organization details.
- **Timelines:** Cleanly formatted Creation and Expiration dates.
- **Infrastructure:** Associated Name Servers (DNS).

### 🛰️ Nmap Scanner

A Pythonic wrapper for the Nmap engine providing three pre-configured scan profiles:

- **[1] Quick Scan:** Rapid discovery of the top 100 common ports (`-F`).
- **[2] Comprehensive Scan:** Aggressive service detection, OS fingerprinting, and traceroute (`-A -v`).
- **[3] Stealth Scan:** TCP SYN scanning to bypass simple firewalls and minimize log footprints (`-sS`).

### 🌐 Subfinder

Subdomain enumeration via [ProjectDiscovery's Subfinder](https://github.com/projectdiscovery/subfinder):

- Fast passive subdomain discovery.
- Silent output piped directly into the OwlSec UI.

### 🗺️ Amass

Deep subdomain enumeration via [OWASP Amass](https://github.com/owasp-amass/amass):

- **Passive Mode:** Non-intrusive enumeration from public sources.
- **Active Mode:** DNS brute-force and zone transfer attempts.

### 📡 HTTPX Probe

Live host detection via [ProjectDiscovery's HTTPX](https://github.com/projectdiscovery/httpx):

- Probe a single domain or a file containing a list of hosts.
- Reports HTTP status codes, page titles, and detected technologies.

### 🔎 JS Recon

JavaScript file analysis for secrets and endpoints:

- Auto-discovers JS files linked from a target page.
- Scans for: API keys, AWS credentials, secrets/tokens, S3 buckets, email addresses, internal IPs, subdomains, and API endpoints.
- Supports both page crawl mode and direct JS URL analysis.

### 🛠️ Intelligent Dependency Management

Built-in logic to ensure the tool runs smoothly on any system:

- **Python Libraries:** Automatically detects and installs missing libraries via `pip`.
- **Binary Check:** Verifies external tools (Nmap, Subfinder, Amass, HTTPX) are in PATH before attempting scans.

---

## 📋 Technical Requirements

| Requirement | Details |
|---|---|
| Python | 3.8 or higher |
| Nmap | Required for port scanning |
| Subfinder | Required for subdomain enumeration |
| Amass | Required for deep subdomain enumeration |
| HTTPX | Required for live host probing |
| Root/Admin | Required for Stealth and Comprehensive Nmap scans |

Python library dependencies are handled automatically or via `pip install -r requirements.txt`.

---

## 🛠️ Installation Guide

### Linux (Debian/Ubuntu/Kali/Parrot)

```bash
sudo apt update && sudo apt install nmap python3-pip -y
git clone https://github.com/D3adshotH8ck/owlsec-tool.git
cd owlsec-tool
pip install -r requirements.txt
python3 owlsec.py
```

### Windows

1. Install [Python 3.8+](https://python.org/downloads/) and [Nmap](https://nmap.org/download.html) — ensure both are added to PATH during install.
2. Open a terminal in the project folder:

```powershell
git clone https://github.com/D3adshotH8ck/owlsec-tool.git
cd OwlSec-Tool
pip install -r requirements.txt
python owlsec.py
```

### Optional: Go-based tools

For Subfinder, Amass, and HTTPX install Go first, then:

```bash
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install -v github.com/owasp-amass/amass/v4/...@master
go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest
```

---

## ⚙️ Usage

```
python3 owlsec.py        # Linux
python owlsec.py         # Windows
sudo python3 owlsec.py   # Linux — required for Stealth/Comprehensive Nmap scans
```

The interactive menu will load on launch. Use number keys to navigate between modules.

---

## ⚠️ Legal Disclaimer

**This tool is intended for authorized security testing and educational purposes only.**

Use of OwlSec against systems without explicit written permission from the system owner is illegal and unethical. The developers assume no liability for any misuse or damage caused by this tool. Always ensure you have proper authorization before conducting any reconnaissance or scanning activities.

---

## 👥 Credits

Developed by **D3adshot & Sha** — OwlSec Community.
