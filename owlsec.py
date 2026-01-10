#!/usr/bin/env python3
import platform
import os
import sys
import psutil
import time
import socket
import subprocess
import shutil
from datetime import timedelta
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

import nmap
import whois

try:
    import distro
except ImportError:
    distro = None

init(autoreset=True)

# Core

def check_nmap_engine():
    if shutil.which("nmap") is None:
        print(f"{Fore.RED}[!] Nmap Engine not found!")
        print(f"{Fore.WHITE} Please install Nmap: sudo apt install nmap (Linux) or visit nmap.org (Windows)")
        return False
    return True

def get_size(bytes, suffix="B"):
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor: return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor

def get_uptime():
    try:
        boot_time_timestamp = psutil.boot_time()
        uptime_seconds = time.time() - boot_time_timestamp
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

# Tool's

def nmap_scan_menu():
    if not check_nmap_engine():
        input("Press enter to Return...")
        return
    
    nm = nmap.PortScanner()
    clear_screen()
    print(f"{Fore.RED}--- OwlSec Nmap Scanner ---")
    print(f"{Fore.WHITE}[1] Quick Scan (Common Ports)")
    print(f"{Fore.WHITE}[2] Comprehensive Scan (-A -v) {Fore.RED}*Needs Root*")
    print(f"{Fore.WHITE}[3] Stealth Scan (Syn Scan)     {Fore.RED}*Needs Root*")
    print(f"{Fore.WHITE}[4] Return to Main Menu")
    
    choice = input(f"\n{Fore.YELLOW}Select Option > {Fore.WHITE}")
    if choice == "4": return

    # Linux-Specific Root Check for Options 2 & 3
    if choice in ["2", "3"] and os.name != 'nt':
        if os.geteuid() != 0:
            print(f"\n{Fore.RED}[!] Error: This scan type requires root privileges.")
            print(f"{Fore.YELLOW}[*] Hint: Try running with 'sudo ./owlsec.py'")
            input("\nPress Enter to return...")
            return

    target = input(f"{Fore.YELLOW}Enter Target IP/Domain: {Fore.WHITE}").strip()
    if not target: return

    try:
        print(f"{Fore.CYAN}[*] Initializing Nmap scan on {target}...")
        args = "-F" if choice == "1" else "-A -v" if choice == "2" else "-sS"
        nm.scan(hosts=target, arguments=args)
        
        for host in nm.all_hosts():
            print(f"\n{Fore.GREEN}● {Fore.WHITE}Host: {Fore.CYAN}{host} ({nm[host].hostname()})")
            print(f"{Fore.GREEN}● {Fore.WHITE}Status: {Fore.GREEN if nm[host].state() == 'up' else Fore.RED}{nm[host].state().upper()}")
            
            for proto in nm[host].all_protocols():
                print(f"\n{Fore.YELLOW}PORT      STATE     SERVICE")
                print(f"{Fore.YELLOW}----      -----     -------")
                ports = nm[host][proto].keys()
                for port in sorted(ports):
                    state = nm[host][proto][port]['state']
                    service = nm[host][proto][port]['name']
                    # Clean column alignment for Linux terminals
                    print(f"{Fore.WHITE}{str(port).ljust(10)}{state.ljust(10)}{service}")
                    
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

    target = input(f"{Fore.YELLOW}Enter Domain to investigate: {Fore.WHITE}").strip()
    if not target: return

    try:
        print(f"{Fore.CYAN}[*] Querying WHOIS servers for {target}...")
        results = whois.whois(target)
        def format_date(d):
            if isinstance(d, list): d = d[0]
            return d.strftime("%Y-%m-%d") if d else "N/A"

        print(f"\n{Fore.GREEN}[+] ANALYSIS COMPLETE:")
        print(f"{Fore.CYAN}Registrar:   {Fore.WHITE}{results.registrar}")
        print(f"{Fore.CYAN}Org:         {Fore.WHITE}{results.org}")
        print(f"{Fore.CYAN}Creation:    {Fore.WHITE}{format_date(results.creation_date)}")
        print(f"{Fore.CYAN}Expiration:  {Fore.WHITE}{format_date(results.expiration_date)}")
        ns = results.name_servers
        ns_str = ", ".join(ns) if isinstance(ns, list) else str(ns)
        print(f"{Fore.CYAN}Name Servers:{Fore.WHITE} {ns_str}")
    except Exception as e:
        print(f"{Fore.RED}[!] Could not retrieve data: {e}")
    input(f"\n{Fore.YELLOW}Press Enter to return to main view...")

def draw_fetch():
    uname = platform.uname()
    host_name = socket.gethostname()
    kernel = uname.release
    user = os.getlogin()
    if platform.system() == "Linux":
        os_name = f"{distro.name(pretty=True)}" if distro else "Linux"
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
        f"{c_white}                          v1.2 (D3adshot, Sha, OwlSec)  "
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

# Loop

if __name__ == "__main__":
    while True:
        try:
            draw_fetch()
            print(f"{Fore.CYAN}COMMANDS: {Fore.WHITE}[1] WHOIS Lookup  [2] Nmap Scanner  [3] Refresh  [4] Exit")
            cmd = input(f"{Fore.YELLOW}OwlSec > {Fore.WHITE}")

            if cmd == "1": perform_whois()
            elif cmd == "2": nmap_scan_menu()
            elif cmd == "3": continue
            elif cmd == "4": sys.exit()
        except KeyboardInterrupt:
            sys.exit()