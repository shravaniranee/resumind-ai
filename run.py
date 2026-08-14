"""Resumind AI — dual-server launcher.

Starts both the FastAPI backend (port 8000) and the Streamlit frontend
(port 8501) as child processes.  Press Ctrl+C to stop both.

Usage:
    uv run python run.py
"""

import os
import signal
import subprocess
import sys


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    env = {**os.environ, "PYTHONPATH": root}

    procs: list[subprocess.Popen] = []

    try:
        # 1. Start FastAPI backend
        api_proc = subprocess.Popen(
            [
                sys.executable, "-m", "uvicorn",
                "backend.app:app",
                "--host", "0.0.0.0",
                "--port", "8000",
                "--reload",
            ],
            cwd=root,
            env=env,
        )
        procs.append(api_proc)
        print("✦ FastAPI backend starting on http://localhost:8000")
        print("  Docs: http://localhost:8000/docs")

        # 2. Start Streamlit frontend
        st_proc = subprocess.Popen(
            [
                sys.executable, "-m", "streamlit",
                "run", "app.py",
                "--server.port", "8501",
                "--server.headless", "true",
            ],
            cwd=root,
            env=env,
        )
        procs.append(st_proc)
        print("✦ Streamlit frontend starting on http://localhost:8501")
        print()
        print("Press Ctrl+C to stop both servers.")
        print()

        # Wait for either process to exit
        for proc in procs:
            proc.wait()

    except KeyboardInterrupt:
        print("\nShutting down...")
        for proc in procs:
            proc.send_signal(signal.SIGTERM)
        for proc in procs:
            proc.wait(timeout=5)
        print("Both servers stopped.")


if __name__ == "__main__":
    main()
