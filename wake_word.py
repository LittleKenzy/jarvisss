def is_wake_word(text):
    """
    Checks if the text starts with the wake word 'jarvis'.
    """
    if not text:
        return False
    
    # We check if 'jarvis' is in the beginning
    # Allows for "jarvis buka..." or "jarvis, buka..."
    return text.strip().startswith("jarvis")

def extract_command(text):
    """
    Removes 'jarvis' from the start and returns the rest of the command.
    """
    if not text:
        return ""
    
    # Remove 'jarvis' and any following punctuation/whitespace
    # Simple replace for the first occurrence
    cmd = text.replace("jarvis", "", 1).strip()
    
    # Clean up leading comma if pause ("Jarvis, command") interpreted as comma
    if cmd.startswith(",") or cmd.startswith("."):
        cmd = cmd[1:].strip()
        
    return cmd
