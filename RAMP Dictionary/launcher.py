import subprocess
import webbrowser
import time
import socket

subprocess.Popen(
    ["python", "-m", "streamlit", "run", "app.py"]
)

# Wait until Streamlit is actually running
while True:
    try:
        socket.create_connection(("localhost", 8501), timeout=1)
        break
    except:
        time.sleep(1)

webbrowser.open("http://localhost:8501")