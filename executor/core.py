import sys
import subprocess
import shutil
import os
from .smart_app import SmartAppDetector

# Initialize detector
detector = SmartAppDetector()

def check_installed(prog_name):
    """Check if a program is installed via PATH."""
    return shutil.which(prog_name) is not None

def get_base_command(cmd_str):
    """Extract the first word (command) from a shell string."""
    return cmd_str.split()[0]

def execute_action(action_type, command):
    """
    Executes an action based on type.
    Returns (Success: bool, Message: str)
    """
    
    # Pre-process command to resolve smart placeholders
    final_command = detector.resolve_command_str(command)
    
    # 1. Validate existence for app/shell
    prog = get_base_command(final_command)
    
    # Special handling for hotkeys
    if action_type == 'hotkey':
        if sys.platform != 'linux':
             return False, "Fitur hotkey saat ini hanya support Linux (xdotool)."
             
        if not check_installed('xdotool'):
            return False, "Belum terinstal. Jangan nyuruh aneh-aneh."
        
        try:
            subprocess.run(['xdotool', 'key', final_command], check=True)
            return True, "OK"
        except Exception as e:
            return False, f"Error hotkey: {e}"

    # Handling for shell/app
    elif action_type in ['shell', 'app']:
        # ... (rest of the logic)
        # If the resolved command still has a '$' it means detection failed
        if "$" in final_command and final_command == command:
             # Detection didn't change it, or failed to find replacement
             pass 

        # SMART EXECUTION: Check if app is already running (GUI apps only)
        # We only try this heuristic if it looks like a simple command (single word or likely binary)
        # AND it is not "obs" because OBS needs special handling (unless just focusing)
        # Actually user wants "all apps".
        
        is_running = False
        if action_type == 'app' and sys.platform == 'linux':
            try:
                # Get list of windows with class names (-x)
                # wmctrl -l -x
                # Output: 0x... ... class.Name machine Title
                result = subprocess.run(['wmctrl', '-l', '-x'], capture_output=True, text=True)
                
                # Check if prog matches any class or name in the list (case insensitive)
                # Prog might be "code", "brave", "firefox"
                # Window class might be "code.Code", "brave-browser.Brave-browser"
                
                # We do a loose check
                for line in result.stdout.splitlines():
                    parts = line.split()
                    if len(parts) > 2:
                        win_class = parts[2].lower()
                        # If detecting "brave", allow "brave-browser"
                        if prog.lower() in win_class:
                           is_running = True
                           break
                
                if is_running:
                    subprocess.run(['wmctrl', '-x', '-a', win_class], check=True)
                    return True, f"Fokus ke {prog} (sudah berjalan)."
            except Exception as e:
                # Fail silently and fall back to launch
                pass
        
        elif action_type == 'focus':
            if sys.platform != 'linux':
                return False, "Fitur focus support Linux (wmctrl) only."
                
            if not check_installed('wmctrl'):
                return False, "Belum terinstal. Jangan nyuruh aneh-aneh."
            try:
                subprocess.run(['wmctrl', '-a', final_command], check=True)
                return True, "Fokus window."
            except:
                 return False, "Window tidak ditemukan."

    return False, "Tipe perintah tidak dikenal."
