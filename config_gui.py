import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import re

CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config', 'commands.json')

class JarvisConfigGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("JARVIS Command Manager")
        self.root.geometry("600x500")
        
        # Data
        self.commands = {}
        
        # UI Layout
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        # List Frame
        list_frame = ttk.Frame(self.root, padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Columns
        columns = ('phrase', 'type', 'cmd')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        self.tree.heading('phrase', text='Voice Trigger')
        self.tree.heading('type', text='Type')
        self.tree.heading('cmd', text='Action/Command')
        self.tree.column('phrase', width=150)
        self.tree.column('type', width=80)
        self.tree.column('cmd', width=250)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Input Frame
        input_frame = ttk.LabelFrame(self.root, text="Add/Edit Command", padding="10")
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(input_frame, text="Phrase:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.entry_phrase = ttk.Entry(input_frame, width=30)
        self.entry_phrase.grid(row=0, column=1, padx=5, sticky=tk.W)

        ttk.Label(input_frame, text="Type:").grid(row=0, column=2, padx=5, sticky=tk.W)
        self.type_var = tk.StringVar(value="app")
        self.combo_type = ttk.Combobox(input_frame, textvariable=self.type_var, values=('app', 'shell', 'hotkey'), state='readonly', width=10)
        self.combo_type.grid(row=0, column=3, padx=5, sticky=tk.W)

        ttk.Label(input_frame, text="Command:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.entry_cmd = ttk.Entry(input_frame, width=50)
        self.entry_cmd.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky=tk.W)

        # Buttons Frame
        btn_frame = ttk.Frame(self.root, padding="10")
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="Add / Update", command=self.add_command).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_command).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Save Changes", command=self.save_data).pack(side=tk.RIGHT, padx=5)

        # Bind select
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def load_data(self):
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, 'r') as f:
                self.commands = json.load(f)
        else:
            self.commands = {}
        self.refresh_tree()

    def refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for phrase, data in self.commands.items():
            self.tree.insert('', tk.END, values=(phrase, data['type'], data['cmd']))

    def add_command(self):
        phrase = self.entry_phrase.get().strip().lower()
        cmd_type = self.type_var.get()
        cmd_str = self.entry_cmd.get().strip()

        if not phrase or not cmd_str:
            messagebox.showerror("Error", "Phrase and Command are required.")
            return

        # Validation: No symbols allowed in phrase (alphanumeric + spaces only)
        if not re.match(r'^[a-z0-9\s]+$', phrase):
            messagebox.showerror("Error", "Voice phrase cannot contain symbols.\nOnly letters, numbers, and spaces allowed.")
            return

        # Check for duplicate
        if phrase in self.commands:
            # Check if it's an update (value changed) or just re-adding identical
            current_data = self.commands[phrase]
            if current_data['type'] == cmd_type and current_data['cmd'] == cmd_str:
                messagebox.showinfo("Info", "Command already exists and is identical.")
                return
            
            # Ask for confirmation to overwrite
            confirm = messagebox.askyesno("Duplicate/Update", f"Command '{phrase}' already exists.\nOverwrite it?")
            if not confirm:
                return

        self.commands[phrase] = {
            "type": cmd_type,
            "cmd": cmd_str,
            "feedback": f"Execute {phrase}" 
        }
        self.refresh_tree()
        self.clear_inputs()
        # Optional: Select the newly added item? 
        messagebox.showinfo("Success", f"Command '{phrase}' {'updated' if phrase in self.commands else 'added'}.")

    def delete_command(self):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        phrase = item['values'][0]
        if phrase in self.commands:
            del self.commands[phrase]
            self.refresh_tree()
            self.clear_inputs()

    def save_data(self):
        try:
            with open(CONFIG_PATH, 'w') as f:
                json.dump(self.commands, f, indent=4)
            messagebox.showinfo("Success", "Configuration saved! JARVIS will reload automatically.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        vals = item['values']
        
        self.entry_phrase.delete(0, tk.END)
        self.entry_phrase.insert(0, vals[0])
        
        self.type_var.set(vals[1])
        
        self.entry_cmd.delete(0, tk.END)
        self.entry_cmd.insert(0, vals[2])

    def clear_inputs(self):
        self.entry_phrase.delete(0, tk.END)
        self.entry_cmd.delete(0, tk.END)

def main():
    root = tk.Tk()
    app = JarvisConfigGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
