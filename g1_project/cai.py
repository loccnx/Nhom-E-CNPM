import subprocess, sys
subprocess.check_call([sys.executable, "-m", "venv", ".venv"])
subprocess.check_call([r".venv\Scripts\python.exe", "-m", "pip", "install", "datasets"])
print("CAI XONG")