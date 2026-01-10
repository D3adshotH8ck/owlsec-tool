# 🦉 OwlSec Multi-Tool v1.2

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

### 🔍 WHOIS Lookup Module

Passive reconnaissance tool to extract registration data from global WHOIS servers:

- **Domain Ownership:** Registrar name and Organization details.
- **Timelines:** Cleanly formatted Creation and Expiration dates.
- **Infrastructure:** Associated Name Servers (DNS).

### 🛰️ Nmap Scanner Submenu

A Pythonic wrapper for the Nmap engine providing three pre-configured scan profiles:

- **[1] Quick Scan:** Rapid discovery of the top 100 common ports (`-F`).
- **[2] Comprehensive Scan:** Aggressive service detection, OS fingerprinting, and traceroute (`-A -v`).
- **[3] Stealth Scan:** TCP SYN scanning to bypass simple firewalls and minimize log footprints (`-sS`).

### 🛠️ Intelligent Dependency Management

Built-in logic to ensure the tool runs smoothly on any system:

- **Python Libraries:** Automatically detects and offers to install missing libraries (`python-nmap`, `python-whois`, etc.) via `pip`.
- **Binary Check:** Verifies if the Nmap engine is installed in the system PATH before attempting scans.

---

## 📋 Technical Requirements

To use the network scanning features, the following must be present:

1. **Python 3.8+**
2. **Nmap Binary:** The core engine must be installed on the host OS.
3. **Root/Admin Access:** Required for raw packet manipulation (Stealth/Comprehensive scans).

---

## 🛠️ Installation Guide

### 1. System Prerequisites

Ensure you have the **Nmap binary** installed on your system.

**For Debian/Ubuntu/Kali/Parrot:**

```bash
sudo apt update && sudo apt install nmap python3-pip -y
```
