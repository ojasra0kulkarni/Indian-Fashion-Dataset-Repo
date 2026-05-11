import subprocess
import sys
import os
import time

def run_backend():
    print("Starting Backend...")
    return subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--reload", "--port", "8000"], cwd="backend")

def run_frontend():
    print("Starting Frontend...")
    # Use shell=True for npm on Windows
    return subprocess.Popen(["npm", "run", "dev"], cwd=".", shell=True)

if __name__ == "__main__":
    # Install backend deps first
    print("Installing backend dependencies...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"])
    
    be_proc = run_backend()
    time.sleep(2)
    fe_proc = run_frontend()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down...")
        be_proc.terminate()
        fe_proc.terminate()
