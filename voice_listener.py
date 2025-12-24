import speech_recognition as sr
from ctypes import *
from contextlib import contextmanager

import sys

# ALSA Error Suppression context manager (Linux Only)
@contextmanager
def no_alsa_error():
    if sys.platform != 'linux':
        yield
        return

    try:
        ERROR_HANDLER_FUNC = CFUNCTYPE(None, c_char_p, c_int, c_char_p, c_int, c_char_p)
        def py_error_handler(filename, line, function, err, fmt):
            pass
        c_error_handler = ERROR_HANDLER_FUNC(py_error_handler)
        
        asound = cdll.LoadLibrary('libasound.so')
        asound.snd_lib_error_set_handler(c_error_handler)
        yield
        asound.snd_lib_error_set_handler(None)
    except:
        yield

class VoiceListener:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjusting for ambient noise inside the context to suppress initial startup errors
        with no_alsa_error():
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
                self.recognizer.pause_threshold = 0.8  # Slight delay to capture full phrase

    def listen(self):
        """
        Listens to the microphone and returns recognized text (lowercase).
        Returns None if no speech or error.
        """
        try:
            with no_alsa_error():
                with self.microphone as source:
                    # Listen with a timeout to prevent hanging forever if silent
                    try:
                        audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                    except sr.WaitTimeoutError:
                        return None
                
            text = self.recognizer.recognize_google(audio, language="id-ID")
            return text.lower()
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            print("Error: Layanan Google Speech tidak dapat dijangkau.")
            return None
        except Exception as e:
            # Silent fail to adhere to "No output" strictness (optional, but good for stability)
            return None
