import platform
import socket
import time
from datetime import datetime, timezone

import psutil
import requests

API_URL = "http://127.0.0.1:8000/metrics"


def collect_metrics() -> dict:
    """Collect basic metrics from the current computer."""
    return {
        "hostname": socket.gethostname(),
        "os": platform.system(),
        "os_version": platform.release(),
        "cpu": psutil.cpu_percent(interval=1),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage("/").percent,
        "time": datetime.now(timezone.utc).isoformat(),
    }


def print_metrics(metrics: dict) -> None:
    """Print collected metrics in a readable format."""
    print("=" * 40)
    print(f"Hostname: {metrics['hostname']}")
    print(f"OS: {metrics['os']} {metrics['os_version']}")
    print(f"CPU: {metrics['cpu']}%")
    print(f"RAM: {metrics['ram']}%")
    print(f"Disk: {metrics['disk']}%")
    print(f"Time: {metrics['time']}")


def send_metrics(metrics: dict) -> None:
    """Send the current metrics to the FastAPI backend."""
    payload = {
        "hostname": metrics["hostname"],
        "cpu": metrics["cpu"],
        "ram": metrics["ram"],
        "disk": metrics["disk"],
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=5)
        response.raise_for_status()
        print(f"Server response: {response.status_code}")
    except requests.exceptions.RequestException as error:
        print(f"Server is unavailable: {error}")


def main() -> None:
    """Collect and send metrics continuously until stopped."""
    try:
        while True:
            metrics = collect_metrics()
            print_metrics(metrics)
            send_metrics(metrics)
            time.sleep(5)
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")


if __name__ == "__main__":
    main()