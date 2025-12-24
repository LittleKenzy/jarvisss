import sys
from obswebsocket import obsws, requests

# Default settings
HOST = 'localhost'
PORT = 4455
PASSWORD = '' # User needs to set this if they have one

def run_obs_command(command):
    try:
        ws = obsws(HOST, PORT, PASSWORD)
        ws.connect()
    except Exception as e:
        print("Error: Gagal konek ke OBS. Pastikan OBS menyala dan WebSocket (v5/v4) aktif.")
        return False

    try:
        if command == 'start_stream':
            ws.call(requests.StartStream())
        elif command == 'stop_stream':
            ws.call(requests.StopStream())
        elif command == 'start_record':
            ws.call(requests.StartRecord())
        elif command == 'stop_record':
            ws.call(requests.StopRecord())
        else:
            print("Unknown OBS command")
            ws.disconnect()
            return False
        
        ws.disconnect()
        return True
    except Exception as e:
        print(f"Error eksekusi OBS: {e}")
        ws.disconnect()
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python obs_wrapper.py [start_stream|stop_stream|start_record|stop_record]")
    else:
        run_obs_command(sys.argv[1])
