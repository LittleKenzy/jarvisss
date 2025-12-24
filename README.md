# JARVIS - Voice Controlled OS Executor

JARVIS is a strict voice command executor (not a chatbot) designed to control your OS, launch apps, and manage streaming tools like OBS.

## Requirements
*   **Linux**: `python3`, `xdotool`, `wmctrl`, `tk`, `espeak`
*   **Windows**: Python 3.10+

## Installation (Source)
1.  **Install System Deps (Linux / Arch)**:
    ```bash
    sudo pacman -S python-pyaudio tk tcl wmctrl xdotool espeak alsa-utils
    ```
2.  **Install Python Libs**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage
**Run normally:**
```bash
python main.py
```
**Open Settings GUI:**
```bash
python main.py --config
```
*Tip: You can also say "Jarvis, buka setting" to open the GUI.*

## Build / Release (Standalone App)

### Linux
To build a standalone executable:
```bash
pyinstaller --onefile --add-data "config:config" --name "jarvis_linux" main.py
```
The binary will be in `dist/jarvis_linux`.
Run with: `./dist/jarvis_linux`

### Windows
1.  Copy this project folder to Windows.
2.  Double-click **`build_windows.bat`**.
3.  The executable `jarvis_win.exe` will appear in the `dist/` folder.

## Features
*   **Smart Launch**: `buka [app]` (e.g. "Jarvis buka spotify").
*   **Smart Focus**: Switches to app if already running (Linux).
*   **OBS Control**: "Mulai streaming", "Matikan rekaman" (via WebSocket 4455).
*   **Web Search**: "Jarvis cari [query]" or "Jarvis buka youtube [query]".
*   **GUI Manager**: Manage commands visually with validation.
