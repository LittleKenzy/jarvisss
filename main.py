import sys
import os
import argparse
import pyttsx3
from voice_listener import VoiceListener
import wake_word
from command_parser import CommandParser
from executor import execute_action

# Initialize TTS
engine = pyttsx3.init()
def speak(text):
    if not text: return
    engine.say(text)
    engine.runAndWait()

def main():
    # Argument Parsing
    parser_arg = argparse.ArgumentParser(description='JARVIS Voice Executor')
    parser_arg.add_argument('--config', action='store_true', help='Open configuration GUI')
    args = parser_arg.parse_args()

    if args.config:
        try:
            import config_gui
            print("Opening Configuration GUI...")
            config_gui.main()
        except ImportError:
            print("Error: Tkinter tidak ditemukan. Install 'tk' di sistem Anda.")
            print("Arch/Garuda: sudo pacman -S tk")
            print("Lalu mungkin perlu reinstall python pyenv: pyenv install 3.10.13")
        return

    print("JARVIS Starting...")
    
    # Paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, 'config', 'commands.json')
    
    # Init modules
    listener = VoiceListener()
    parser = CommandParser(config_path)
    
    print("JARVIS Ready (" + config_path + ")")
    print(f"Commands: {', '.join(parser.commands.keys())}")
    print("Listening for 'Jarvis'...")

    while True:
        try:
            # 1. Listen
            text = listener.listen()
            if not text:
                continue
                
            # 2. Wake Word Check
            if wake_word.is_wake_word(text):
                print(f"Heard: {text}")
                command_text = wake_word.extract_command(text)
                
                if not command_text:
                    continue
                    
                # 3. Parse Command
                action, key = parser.parse(command_text)
                
                if action:
                    print(f"Executing: {key}")
                    # 4. Execute
                    success, msg = execute_action(action['type'], action['cmd'])
                    
                    if not success:
                        # Error case: App not installed or execution failed
                        # Strict rule: "Belum terinstal. Jangan nyuruh aneh-aneh." if not installed.
                        # The executor checks installation and returns that message.
                        speak(msg)
                        print(f"Error: {msg}")
                    else:
                        # Success feedback (optional based on config)
                        if 'feedback' in action:
                            speak(action['feedback'])
                else:
                    # Command not found in config
                    # Strict rules: "Tanpa wake word -> diam".
                    # But if wake word IS present, should we speak?
                    # Rule: "JARVIS BUKAN AI CERDAS. JARVIS ADALAH COMMAND EXECUTOR."
                    # If command unknown, silence is best or simple "Perintah tidak ditemukan".
                    # I will choose silence to avoid chattiness, adhering to "Tidak ada percakapan".
                    print("Unknown command.")
                    pass
                    
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Critical Error: {e}")

if __name__ == "__main__":
    main()
