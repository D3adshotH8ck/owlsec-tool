#!/usr/bin/env python3
import platform
import os
import sys
import psutil
import time
import socket
from datetime import timedelta
from colorama import Fore, Style, init

# Try to import distro, but we will only use it if we are actually on Linux
try:
    import distro
except ImportError:
    distro = None

# Initialize color settings
init(autoreset=True)

def get_size(bytes, suffix="B"):
    """Scale bytes to its proper format"""
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor

def get_uptime():
    """Get system uptime"""
    try:
        boot_time_timestamp = psutil.boot_time()
        uptime_seconds = time.time() - boot_time_timestamp
        return str(timedelta(seconds=int(uptime_seconds)))
    except:
        return "Unknown"

def get_ip():
    """Get the local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def draw_fetch():
    # 1. Gather Stats
    uname = platform.uname()
    host_name = socket.gethostname()
    kernel = uname.release
    user = os.getlogin()
    
    if platform.system() == "Linux":
        if distro:
            os_name = f"{distro.name(pretty=True)}"
        else:
            os_name = "Linux"
        shell = os.environ.get("SHELL", "Unknown").split("/")[-1]
    else:
        os_name = f"{platform.system()} {platform.release()}"
        shell = "PowerShell" 

    svmem = psutil.virtual_memory()
    ram_usage = f"{get_size(svmem.used)} / {get_size(svmem.total)}"
    ip_addr = get_ip()
    
    # 2. Setup Colors
    c_red = Fore.RED
    c_cyan = Fore.CYAN
    c_white = Fore.WHITE
    c_green = Fore.GREEN
    c_yellow = Fore.YELLOW
    c_blue = Fore.BLUE
    c_magenta = Fore.MAGENTA
    
    # 3. Graphics
    # UPDATED: Aggressive Owl with slanted brows / \ and sharp beak V
    owl_art = [
        f"{c_cyan}   ,_,    ",
        f"{c_cyan}  /{c_red}O{c_cyan},{c_red}O{c_cyan}\\   ", # Slanted angry brows
        f"{c_cyan}  (   )   ",
        f"{c_cyan}   \"V\"    ", # Sharp beak
        f"          ", 
        f"          ",
        f"          " 
    ]

    text_art = [
        f"{c_red} ██████╗ ██╗    ██╗██╗     ███████╗███████╗ ██████╗ ",
        f"{c_red}██╔═══██╗██║    ██║██║     ██╔════╝██╔════╝██╔════╝ ",
        f"{c_red}██║   ██║██║ █╗ ██║██║     ███████╗█████╗  ██║      ",
        f"{c_red}██║   ██║██║███╗██║██║     ╚════██║██╔══╝  ██║      ",
        f"{c_red}╚██████╔╝╚███╔███╔╝███████╗███████║███████╗╚██████╗ ",
        f"{c_red} ╚═════╝  ╚══╝╚══╝ ╚══════╝╚══════╝╚══════╝ ╚═════╝ ",
        f"{c_white}                                   v1.0 (D3adshot)  "
    ]

    clear_screen()
    print("\n") 

    # 4. Print Header (Owl + Text)
    for owl_line, text_line in zip(owl_art, text_art):
        print(f" {owl_line}  {text_line}")

    print("\n")

    # 5. Print Stats (Indented)
    spacer = "           " 
    
    print(f"{spacer}{c_cyan}USER    {c_white}: {user}@{host_name}")
    print(f"{spacer}{c_cyan}OS      {c_white}: {os_name}")
    print(f"{spacer}{c_cyan}KERNEL  {c_white}: {kernel}")
    print(f"{spacer}{c_cyan}UPTIME  {c_white}: {get_uptime()}")
    print(f"{spacer}{c_cyan}SHELL   {c_white}: {shell}")
    print(f"{spacer}{c_cyan}RAM     {c_white}: {ram_usage}")
    print(f"{spacer}{c_cyan}IP      {c_white}: {ip_addr}")
    
    print("\n")
    
    # 6. The "Color Bar" Finish
    print(f"{spacer}   {c_red}███{c_green}███{c_yellow}███{c_blue}███{c_magenta}███{c_cyan}███{c_white}███")
    
    print("\n")
    print(f"{spacer}{c_red}DEV     {c_white}: D3ADSHOT")
    print("\n")

if __name__ == "__main__":
    try:
        draw_fetch()
    except KeyboardInterrupt:
        sys.exit()