import json
import os
import re
import urllib.parse
from difflib import SequenceMatcher

class CommandParser:
    def __init__(self, config_path):
        self.config_path = config_path
        self.last_mtime = 0
        self.commands = {}
        self._load_config()

    def _load_config(self):
        if not os.path.exists(self.config_path):
            self.commands = {}
            return

        # Check mtime
        current_mtime = os.path.getmtime(self.config_path)
        if current_mtime > self.last_mtime:
            try:
                with open(self.config_path, 'r') as f:
                    self.commands = json.load(f)
                self.last_mtime = current_mtime
                # print("Config reloaded.") # noise reduction
            except:
                pass # keep old config if read fails

    def parse(self, text):
        """
        Matches text to a command key.
        Returns: (action_data, command_key) or (None, None)
        """
        # Always check for updates
        self._load_config()

        # 1. Exact/Fuzzy Match from JSON
        best_match = None
        highest_ratio = 0.0
        
        for key in self.commands:
            ratio = SequenceMatcher(None, text, key).ratio()
            if ratio > highest_ratio:
                highest_ratio = ratio
                best_match = key
        
        # Priority to config matches if very similar (> 0.8)
        if highest_ratio > 0.8:
            return self.commands[best_match], best_match
            
        # 2. Dynamic Regex Matching (If no strong config match)
        dynamic_cmd = self._parse_dynamic(text)
        if dynamic_cmd:
             return dynamic_cmd, text

        # 3. Weak Fuzzy Match (> 0.7) allow
        if highest_ratio > 0.7:
             return self.commands[best_match], best_match

        return None, None

    def _parse_dynamic(self, text):
        """
        Check for dynamic patterns like 'buka youtube [query]'
        """
        # Pattern: Buka Youtube [Query]
        match_yt = re.search(r'buka youtube (.+)', text)
        if match_yt:
            query = match_yt.group(1).strip()
            encoded_query = urllib.parse.quote_plus(query)
            return {
                "type": "shell",
                "cmd": f"$BROWSER 'https://www.youtube.com/results?search_query={encoded_query}'",
                "feedback": f"Mencari {query} di Youtube."
            }
            
        # Pattern: Cari/Google [Query]
        match_google = re.search(r'(cari|googling|google) (.+)', text)
        if match_google:
            query = match_google.group(2).strip()
            encoded_query = urllib.parse.quote_plus(query)
            return {
                "type": "shell",
                "cmd": f"$BROWSER 'https://www.google.com/search?q={encoded_query}'",
                "feedback": f"Mencari {query} di Google."
            }

        # Pattern: Generic Buka [App]
        # Checks if the app name exists in PATH
        match_app = re.search(r'buka (.+)', text)
        if match_app:
            app_name = match_app.group(1).strip().lower()
            import shutil
            if shutil.which(app_name):
                return {
                    "type": "app",
                    "cmd": app_name,
                    "feedback": f"Membuka {app_name}."
                }

        return None
