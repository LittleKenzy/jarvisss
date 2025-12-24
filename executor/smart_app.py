import shutil

# Priority lists for application categories
# Ordered by preference
CATEGORIES = {
    "browser": ["google-chrome", "brave", "firefox", "chromium", "opera", "microsoft-edge"],
    "editor": ["code", "subl", "atom", "gedit", "nano", "vim"],
    "terminal": ["gnome-terminal", "konsole", "xfce4-terminal", "xterm", "kitty", "alacritty"],
    "obs": ["obs"],
    "file_manager": ["nautilus", "dolphin", "nemo", "thunar", "explorer.exe"]
}

class SmartAppDetector:
    def __init__(self):
        self.cache = {}

    def get_app(self, category):
        """
        Returns the command for the first installed app in the category.
        Returns None if nothing found.
        """
        if category in self.cache:
            return self.cache[category]

        potential_apps = CATEGORIES.get(category, [])
        for app in potential_apps:
            if shutil.which(app):
                self.cache[category] = app
                return app
        
        return None

    def resolve_command_str(self, cmd_str):
        """
        Replaces placeholders like $BROWSER with the actual detected app.
        Example: "code . && $BROWSER" -> "code . && brave"
        """
        # Map of placeholders to categories
        placeholders = {
            "$BROWSER": "browser",
            "$EDITOR": "editor",
            "$TERMINAL": "terminal",
            "$OBS": "obs",
            "$FILEMANAGER": "file_manager"
        }

        resolved_cmd = cmd_str
        for ph, cat in placeholders.items():
            if ph in resolved_cmd:
                detected = self.get_app(cat)
                if detected:
                    resolved_cmd = resolved_cmd.replace(ph, detected)
                else:
                    # If required app not found, we might want to fail or leave it?
                    # For now, let's leave it and let the executor fail with "not installed"
                    # Or better, return None to signal missing dependency
                    print(f"Warning: No app found for category {cat}")
                    # We continue, likely to fail at execution stage
        
        return resolved_cmd
