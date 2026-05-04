#!/usr/bin/env python3
import platform
import os
import sys
import re
import psutil
import time
import socket
import subprocess
import shutil
from datetime import timedelta
from urllib.parse import urlparse
from colorama import Fore, Style, init

# Dependency
def install_missing(package_name, import_name=None):
    if import_name is None:
        import_name = package_name
    try:
        __import__(import_name)
    except ImportError:
        print(f"{Fore.YELLOW}[!] Missing {package_name}. Attempting auto-install...")
        try:
            cmd = [sys.executable, "-m", "pip", "install", package_name]
            if platform.system() == "Linux":
                cmd.append("--break-system-packages")
            subprocess.check_call(cmd)
            print(f"{Fore.GREEN}[+] Successfully installed {package_name}. Please restart.")
            sys.exit(0)
        except Exception as e:
            print(f"{Fore.RED}[x] Failed to install {package_name}: {e}")
            sys.exit(1)

# Libraries Check
install_missing("python-nmap", "nmap")
install_missing("python-whois", "whois")
install_missing("requests")
install_missing("beautifulsoup4", "bs4")

import nmap
import whois
import requests
import urllib3
from bs4 import BeautifulSoup

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

try:
    import distro
except ImportError:
    distro = None

init(autoreset=True)

# Core

def check_binary(name, install_hint=None):
    if shutil.which(name) is None:
        print(f"{Fore.RED}[!] '{name}' binary not found in PATH.")
        if install_hint:
            print(f"{Fore.YELLOW}[*] {install_hint}")
        else:
            print(f"{Fore.YELLOW}[*] Install '{name}' and ensure it is in your system PATH.")
        return False
    return True

def check_nmap_engine():
    return check_binary("nmap", "sudo apt install nmap  (Linux)  |  nmap.org  (Windows)")

def get_size(size_bytes, suffix="B"):
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if size_bytes < factor: return f"{size_bytes:.2f}{unit}{suffix}"
        size_bytes /= factor

def get_uptime():
    try:
        uptime_seconds = time.time() - psutil.boot_time()
        return str(timedelta(seconds=int(uptime_seconds)))
    except: return "Unknown"

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except: return "127.0.0.1"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def divider():
    print(f"{Fore.YELLOW}{'─' * 55}")

# ── Tools ──────────────────────────────────────────────────────

def nmap_scan_menu():
    if not check_nmap_engine():
        input("\nPress Enter to return...")
        return

    nm = nmap.PortScanner()
    clear_screen()
    print(f"{Fore.RED}--- OwlSec Nmap Scanner ---\n")
    print(f"{Fore.WHITE}[1] Quick Scan        (Top 100 ports, -F)")
    print(f"{Fore.WHITE}[2] Comprehensive Scan (-A -v)  {Fore.RED}*Needs Root*")
    print(f"{Fore.WHITE}[3] Stealth Scan       (SYN)    {Fore.RED}*Needs Root*")
    print(f"{Fore.WHITE}[4] Return")

    choice = input(f"\n{Fore.YELLOW}Select Option > {Fore.WHITE}")
    if choice == "4": return

    if choice in ["2", "3"] and os.name != 'nt':
        if os.geteuid() != 0:
            print(f"\n{Fore.RED}[!] This scan type requires root privileges.")
            print(f"{Fore.YELLOW}[*] Hint: sudo python3 owlsec.py")
            input("\nPress Enter to return...")
            return

    target = input(f"{Fore.YELLOW}Enter Target IP/Domain: {Fore.WHITE}").strip()
    if not target: return

    try:
        print(f"\n{Fore.CYAN}[*] Scanning {target}...")
        args = "-F" if choice == "1" else "-A -v" if choice == "2" else "-sS"
        nm.scan(hosts=target, arguments=args)

        for host in nm.all_hosts():
            print(f"\n{Fore.GREEN}● {Fore.WHITE}Host  : {Fore.CYAN}{host} ({nm[host].hostname()})")
            state_color = Fore.GREEN if nm[host].state() == 'up' else Fore.RED
            print(f"{Fore.GREEN}● {Fore.WHITE}Status: {state_color}{nm[host].state().upper()}")

            for proto in nm[host].all_protocols():
                print(f"\n{Fore.YELLOW}{'PORT':<10}{'STATE':<10}SERVICE")
                divider()
                for port in sorted(nm[host][proto].keys()):
                    state   = nm[host][proto][port]['state']
                    service = nm[host][proto][port]['name']
                    print(f"{Fore.WHITE}{str(port):<10}{state:<10}{service}")

    except Exception as e:
        print(f"{Fore.RED}[!] Scan Error: {e}")
    input(f"\n{Fore.YELLOW}Scan complete. Press Enter to return...")


def perform_whois():
    clear_screen()
    print(f"\n{Fore.RED}██╗    ██╗██╗  ██╗ ██████╗ ██╗███████╗")
    print(f"{Fore.RED}██║    ██║██║  ██║██╔═══██╗██║██╔════╝")
    print(f"{Fore.RED}██║ █╗ ██║███████║██║   ██║██║███████╗")
    print(f"{Fore.RED}██║███╗██║██╔══██║██║   ██║██║╚════██║")
    print(f"{Fore.RED}╚███╔███╔╝██║  ██║╚██████╔╝██║███████║")
    print(f"{Fore.RED} ╚══╝╚══╝ ╚═╝  ╚═╝ ╚═════╝ ╚═╝╚══════╝ Lookup\n")

    target = input(f"{Fore.YELLOW}Enter Domain: {Fore.WHITE}").strip()
    if not target: return

    try:
        print(f"{Fore.CYAN}[*] Querying WHOIS for {target}...")
        results = whois.whois(target)

        def format_date(d):
            if isinstance(d, list): d = d[0]
            return d.strftime("%Y-%m-%d") if d else "N/A"

        print(f"\n{Fore.GREEN}[+] ANALYSIS COMPLETE:")
        divider()
        print(f"{Fore.CYAN}Registrar:   {Fore.WHITE}{results.registrar}")
        print(f"{Fore.CYAN}Org:         {Fore.WHITE}{results.org}")
        print(f"{Fore.CYAN}Creation:    {Fore.WHITE}{format_date(results.creation_date)}")
        print(f"{Fore.CYAN}Expiration:  {Fore.WHITE}{format_date(results.expiration_date)}")
        ns = results.name_servers
        ns_str = ", ".join(ns) if isinstance(ns, list) else str(ns)
        print(f"{Fore.CYAN}Name Servers:{Fore.WHITE} {ns_str}")
    except Exception as e:
        print(f"{Fore.RED}[!] Could not retrieve data: {e}")
    input(f"\n{Fore.YELLOW}Press Enter to return...")


def run_subfinder():
    clear_screen()
    print(f"{Fore.RED}--- OwlSec Subfinder ---\n")
    if not check_binary("subfinder", "go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest"):
        input("\nPress Enter to return...")
        return

    target = input(f"{Fore.YELLOW}Enter Target Domain: {Fore.WHITE}").strip()
    if not target: return

    print(f"\n{Fore.CYAN}[*] Running Subfinder on {target}...")
    divider()
    try:
        result = subprocess.run(
            ["subfinder", "-d", target, "-silent"],
            capture_output=True, text=True, timeout=120
        )
        subdomains = [l.strip() for l in result.stdout.splitlines() if l.strip()]
        if subdomains:
            print(f"{Fore.GREEN}[+] Found {len(subdomains)} subdomain(s):\n")
            for sub in subdomains:
                print(f"  {Fore.WHITE}↳ {Fore.CYAN}{sub}")
        else:
            print(f"{Fore.RED}[!] No subdomains found.")
        if result.stderr.strip():
            print(f"\n{Fore.RED}[!] {result.stderr.strip()}")
    except subprocess.TimeoutExpired:
        print(f"{Fore.RED}[!] Subfinder timed out (2 min).")
    except Exception as e:
        print(f"{Fore.RED}[!] Error: {e}")
    input(f"\n{Fore.YELLOW}Press Enter to return...")


def run_amass():
    clear_screen()
    print(f"{Fore.RED}--- OwlSec Amass ---\n")
    if not check_binary("amass", "go install -v github.com/owasp-amass/amass/v4/...@master"):
        input("\nPress Enter to return...")
        return

    print(f"{Fore.WHITE}[1] Passive Enum  (amass enum -passive)")
    print(f"{Fore.WHITE}[2] Active Enum   (amass enum -active)  {Fore.RED}*Slower*")
    print(f"{Fore.WHITE}[3] Return")
    choice = input(f"\n{Fore.YELLOW}Select Option > {Fore.WHITE}")
    if choice == "3": return

    target = input(f"{Fore.YELLOW}Enter Target Domain: {Fore.WHITE}").strip()
    if not target: return

    flag = "-passive" if choice == "1" else "-active"
    print(f"\n{Fore.CYAN}[*] Running Amass ({flag}) on {target}...")
    divider()
    try:
        result = subprocess.run(
            ["amass", "enum", flag, "-d", target],
            capture_output=True, text=True, timeout=300
        )
        lines = [l.strip() for l in result.stdout.splitlines() if l.strip()]
        if lines:
            print(f"{Fore.GREEN}[+] {len(lines)} result(s):\n")
            for line in lines:
                print(f"  {Fore.WHITE}↳ {Fore.CYAN}{line}")
        else:
            print(f"{Fore.RED}[!] No results returned.")
    except subprocess.TimeoutExpired:
        print(f"{Fore.RED}[!] Amass timed out (5 min limit).")
    except Exception as e:
        print(f"{Fore.RED}[!] Error: {e}")
    input(f"\n{Fore.YELLOW}Press Enter to return...")


def run_httpx():
    clear_screen()
    print(f"{Fore.RED}--- OwlSec HTTPX Probe ---\n")
    if not check_binary("httpx", "go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest"):
        input("\nPress Enter to return...")
        return

    print(f"{Fore.WHITE}[1] Probe single domain")
    print(f"{Fore.WHITE}[2] Probe from file  (one host per line)")
    print(f"{Fore.WHITE}[3] Return")
    choice = input(f"\n{Fore.YELLOW}Select Option > {Fore.WHITE}")
    if choice == "3": return

    if choice == "1":
        target = input(f"{Fore.YELLOW}Enter Domain/IP: {Fore.WHITE}").strip()
        if not target: return
        cmd = ["httpx", "-u", target, "-title", "-status-code", "-tech-detect", "-silent"]
    elif choice == "2":
        filepath = input(f"{Fore.YELLOW}Path to host list file: {Fore.WHITE}").strip()
        if not filepath or not os.path.isfile(filepath):
            print(f"{Fore.RED}[!] File not found: {filepath}")
            input("\nPress Enter to return...")
            return
        cmd = ["httpx", "-l", filepath, "-title", "-status-code", "-tech-detect", "-silent"]
    else:
        return

    print(f"\n{Fore.CYAN}[*] Probing with HTTPX...")
    divider()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        lines = [l.strip() for l in result.stdout.splitlines() if l.strip()]
        if lines:
            for line in lines:
                print(f"  {Fore.WHITE}{line}")
            print(f"\n{Fore.GREEN}[+] {len(lines)} live host(s) found.")
        else:
            print(f"{Fore.RED}[!] No live hosts found.")
    except subprocess.TimeoutExpired:
        print(f"{Fore.RED}[!] HTTPX timed out (2 min).")
    except Exception as e:
        print(f"{Fore.RED}[!] Error: {e}")
    input(f"\n{Fore.YELLOW}Press Enter to return...")


# JS Recon ─────────────────────────────────────────────────────

JS_PATTERNS = {
    "Endpoints":  r'(?:url|endpoint|path|api|route)\s*[=:]\s*["\']([/][^"\'<>\s]{3,})',
    "API Keys":   r'(?i)(?:api[_\-]?key|apikey|access[_\-]?key)\s*[=:]\s*["\']([A-Za-z0-9_\-]{20,})',
    "AWS Keys":   r'((?:AKIA|ASIA)[A-Z0-9]{16})',
    "Secrets":    r'(?i)(?:secret|token|password|passwd|pwd)\s*[=:]\s*["\']([A-Za-z0-9_\-\.]{8,})',
    "S3 Buckets": r'([\w.\-]+\.s3(?:[\.\-][a-z0-9\-]+)?\.amazonaws\.com)',
    "Emails":     r'([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})',
    "IPs":        r'\b((?:[0-9]{1,3}\.){3}[0-9]{1,3})\b',
    "Subdomains": r'https?://([a-zA-Z0-9][\w\-]*(?:\.[\w\-]+){1,})',
}

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; OwlSec/1.3; +https://github.com/OwlSec)"}


def _collect_js_urls(page_url):
    resp = requests.get(page_url, headers=HEADERS, timeout=15, verify=False)
    soup = BeautifulSoup(resp.text, "html.parser")
    parsed = urlparse(page_url)
    base_origin = f"{parsed.scheme}://{parsed.netloc}"
    js_urls = []
    for tag in soup.find_all("script", src=True):
        src = tag["src"]
        if src.startswith("http"):
            js_urls.append(src)
        elif src.startswith("//"):
            js_urls.append(f"{parsed.scheme}:{src}")
        elif src.startswith("/"):
            js_urls.append(f"{base_origin}{src}")
        else:
            js_urls.append(f"{page_url.rstrip('/')}/{src}")
    return list(dict.fromkeys(js_urls))


def _analyze_js(content):
    findings = {}
    for label, pattern in JS_PATTERNS.items():
        matches = list(dict.fromkeys(re.findall(pattern, content)))
        if matches:
            findings[label] = matches
    return findings


def js_recon():
    clear_screen()
    print(f"{Fore.RED}--- OwlSec JS Recon ---\n")
    print(f"{Fore.WHITE}[1] Auto-discover JS files from a page URL")
    print(f"{Fore.WHITE}[2] Analyze a direct JS file URL")
    print(f"{Fore.WHITE}[3] Return")
    choice = input(f"\n{Fore.YELLOW}Select Option > {Fore.WHITE}")
    if choice == "3": return

    target = input(f"{Fore.YELLOW}Enter URL (e.g. https://example.com): {Fore.WHITE}").strip()
    if not target: return
    if not target.startswith("http"):
        target = "https://" + target

    js_urls = []
    try:
        if choice == "1":
            print(f"\n{Fore.CYAN}[*] Crawling {target} for JS files...")
            js_urls = _collect_js_urls(target)
            if js_urls:
                print(f"{Fore.GREEN}[+] Found {len(js_urls)} JS file(s):")
                for u in js_urls:
                    print(f"  {Fore.WHITE}↳ {u}")
            else:
                print(f"{Fore.RED}[!] No external JS files found on that page.")
        elif choice == "2":
            js_urls = [target]
    except Exception as e:
        print(f"{Fore.RED}[!] Failed to reach target: {e}")
        input("\nPress Enter to return...")
        return

    if not js_urls:
        input("\nPress Enter to return...")
        return

    print(f"\n{Fore.CYAN}[*] Analyzing {len(js_urls)} file(s)...")
    divider()

    total = 0
    for js_url in js_urls:
        try:
            r = requests.get(js_url, headers=HEADERS, timeout=15, verify=False)
            findings = _analyze_js(r.text)
            if findings:
                print(f"\n{Fore.GREEN}[+] {js_url}")
                for label, matches in findings.items():
                    print(f"  {Fore.YELLOW}{label}:")
                    for m in matches[:10]:
                        print(f"    {Fore.WHITE}→ {m}")
                    if len(matches) > 10:
                        print(f"    {Fore.RED}    … {len(matches) - 10} more")
                    total += len(matches)
            else:
                print(f"\n{Fore.RED}[-] {js_url}  —  no findings")
        except Exception as e:
            print(f"{Fore.RED}[!] Could not fetch {js_url}: {e}")

    print(f"\n{Fore.GREEN}[+] Total findings: {total}")
    input(f"\n{Fore.YELLOW}Press Enter to return...")


# ── Fetch ──────────────────────────────────────────────────────

def draw_fetch():
    uname = platform.uname()
    host_name = socket.gethostname()
    kernel = uname.release
    try:
        user = os.getlogin()
    except OSError:
        user = os.environ.get("USERNAME") or os.environ.get("USER") or "Unknown"

    if platform.system() == "Linux":
        os_name = distro.name(pretty=True) if distro else "Linux"
        shell = os.environ.get("SHELL", "Unknown").split("/")[-1]
    else:
        os_name = f"{platform.system()} {platform.release()}"
        shell = "PowerShell"

    svmem = psutil.virtual_memory()
    ram_usage = f"{get_size(svmem.used)} / {get_size(svmem.total)}"
    ip_addr = get_ip()
    c_red, c_cyan, c_white = Fore.RED, Fore.CYAN, Fore.WHITE

    owl_art = [
        f"{c_cyan}   ,_,    ", f"{c_cyan}  /{c_red}O{c_cyan},{c_red}O{c_cyan}\\   ",
        f"{c_cyan}  (   )   ", f"{c_cyan}   \"V\"    ", "          ", "          ", "          "
    ]
    text_art = [
        f"{c_red} ██████╗ ██╗    ██╗██╗     ███████╗███████╗ ██████╗ ",
        f"{c_red}██╔═══██╗██║    ██║██║     ██╔════╝██╔════╝██╔════╝ ",
        f"{c_red}██║   ██║██║ █╗ ██║██║     ███████╗█████╗  ██║      ",
        f"{c_red}██║   ██║██║███╗██║██║     ╚════██║██╔══╝  ██║      ",
        f"{c_red}╚██████╔╝╚███╔███╔╝███████╗███████║███████╗╚██████╗ ",
        f"{c_red} ╚═════╝  ╚══╝╚══╝ ╚══════╝╚══════╝╚══════╝ ╚═════╝ ",
        f"{c_white}                          v1.3 (D3adshot, Sha)  "
    ]
    clear_screen()
    print("\n")
    for owl_line, text_line in zip(owl_art, text_art):
        print(f" {owl_line}  {text_line}")

    print("\n")
    spacer = "           "
    print(f"{spacer}{c_cyan}USER    {c_white}: {user}@{host_name}")
    print(f"{spacer}{c_cyan}OS      {c_white}: {os_name}")
    print(f"{spacer}{c_cyan}KERNEL  {c_white}: {kernel}")
    print(f"{spacer}{c_cyan}UPTIME  {c_white}: {get_uptime()}")
    print(f"{spacer}{c_cyan}SHELL   {c_white}: {shell}")
    print(f"{spacer}{c_cyan}RAM     {c_white}: {ram_usage}")
    print(f"{spacer}{c_cyan}IP      {c_white}: {ip_addr}")
    print(f"\n{spacer}   {c_red}███{Fore.GREEN}███{Fore.YELLOW}███{Fore.BLUE}███{Fore.MAGENTA}███{c_cyan}███{c_white}███\n")

# ── Main Loop ──────────────────────────────────────────────────

if __name__ == "__main__":
    while True:
        try:
            draw_fetch()
            print(f"{Fore.CYAN}  [1]{Fore.WHITE} WHOIS    "
                  f"{Fore.CYAN}[2]{Fore.WHITE} Nmap     "
                  f"{Fore.CYAN}[3]{Fore.WHITE} Subfinder")
            print(f"{Fore.CYAN}  [4]{Fore.WHITE} Amass    "
                  f"{Fore.CYAN}[5]{Fore.WHITE} HTTPX    "
                  f"{Fore.CYAN}[6]{Fore.WHITE} JS Recon")
            print(f"{Fore.CYAN}  [7]{Fore.WHITE} Refresh  "
                  f"{Fore.CYAN}[8]{Fore.WHITE} Exit\n")
            cmd = input(f"{Fore.YELLOW}OwlSec > {Fore.WHITE}")

            if   cmd == "1": perform_whois()
            elif cmd == "2": nmap_scan_menu()
            elif cmd == "3": run_subfinder()
            elif cmd == "4": run_amass()
            elif cmd == "5": run_httpx()
            elif cmd == "6": js_recon()
            elif cmd == "7": continue
            elif cmd == "8": sys.exit()
        except KeyboardInterrupt:
            sys.exit()
