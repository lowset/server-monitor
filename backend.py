import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()

DATABASE_PATH = Path(__file__).with_name("metrics.db")


class Metrics(BaseModel):
    hostname: str
    cpu: float
    ram: float
    disk: float


def create_database() -> None:
    """Create the metrics table if it does not already exist."""
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hostname TEXT NOT NULL,
                cpu REAL NOT NULL,
                ram REAL NOT NULL,
                disk REAL NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


create_database()


@app.get("/")
def root():
    return {
        "message": "Server Monitor API is running!"
    }


@app.post("/metrics")
def receive_metrics(metrics: Metrics):
    created_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            """
            INSERT INTO metrics (hostname, cpu, ram, disk, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                metrics.hostname,
                metrics.cpu,
                metrics.ram,
                metrics.disk,
                created_at,
            ),
        )
        connection.commit()

    print("\n===== New metrics saved =====")
    print(f"Hostname: {metrics.hostname}")
    print(f"CPU: {metrics.cpu}%")
    print(f"RAM: {metrics.ram}%")
    print(f"Disk: {metrics.disk}%")
    print(f"Time: {created_at}")

    return {
        "status": "ok",
        "message": "Metrics saved"
    }


@app.get("/metrics")
def get_metrics(limit: int = 20):
    safe_limit = max(1, min(limit, 100))

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT id, hostname, cpu, ram, disk, created_at
            FROM metrics
            ORDER BY id DESC
            LIMIT ?
            """,
            (safe_limit,),
        ).fetchall()

    return [dict(row) for row in rows]


# Dashboard route
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Server Monitor</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body {
                margin: 0;
                font-family: Arial, sans-serif;
                background: #111827;
                color: #f9fafb;
            }

            .container {
                max-width: 1100px;
                margin: 0 auto;
                padding: 32px 20px;
            }

            h1 {
                margin-bottom: 8px;
            }

            .subtitle {
                color: #9ca3af;
                margin-bottom: 24px;
            }

            .cards {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 16px;
                margin-bottom: 24px;
            }

            .card {
                background: #1f2937;
                border-radius: 14px;
                padding: 20px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
            }

            .label {
                color: #9ca3af;
                font-size: 14px;
            }

            .value {
                font-size: 32px;
                font-weight: bold;
                margin-top: 8px;
            }

            .status-online {
                color: #22c55e;
            }

            .chart-box,
            .table-box {
                background: #1f2937;
                border-radius: 14px;
                padding: 20px;
                margin-bottom: 24px;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th,
            td {
                padding: 12px;
                text-align: left;
                border-bottom: 1px solid #374151;
            }

            th {
                color: #9ca3af;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Server Monitor</h1>
            <div class="subtitle" id="hostname">Waiting for metrics...</div>

            <div class="cards">
                <div class="card">
                    <div class="label">Status</div>
                    <div class="value status-online" id="status">Online</div>
                </div>
                <div class="card">
                    <div class="label">CPU</div>
                    <div class="value" id="cpu">-</div>
                </div>
                <div class="card">
                    <div class="label">RAM</div>
                    <div class="value" id="ram">-</div>
                </div>
                <div class="card">
                    <div class="label">Disk</div>
                    <div class="value" id="disk">-</div>
                </div>
            </div>

            <div class="chart-box">
                <canvas id="metricsChart"></canvas>
            </div>

            <div class="table-box">
                <h2>Latest metrics</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Time</th>
                            <th>CPU</th>
                            <th>RAM</th>
                            <th>Disk</th>
                        </tr>
                    </thead>
                    <tbody id="metricsTable"></tbody>
                </table>
            </div>
        </div>

        <script>
            const chartContext = document.getElementById("metricsChart").getContext("2d");
            const metricsChart = new Chart(chartContext, {
                type: "line",
                data: {
                    labels: [],
                    datasets: [
                        { label: "CPU %", data: [] },
                        { label: "RAM %", data: [] },
                        { label: "Disk %", data: [] }
                    ]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100
                        }
                    }
                }
            });

            async function loadMetrics() {
                try {
                    const response = await fetch("/metrics?limit=20");
                    const metrics = await response.json();

                    if (metrics.length === 0) {
                        return;
                    }

                    const latest = metrics[0];
                    document.getElementById("hostname").textContent = latest.hostname;
                    document.getElementById("cpu").textContent = `${latest.cpu}%`;
                    document.getElementById("ram").textContent = `${latest.ram}%`;
                    document.getElementById("disk").textContent = `${latest.disk}%`;

                    const chronological = [...metrics].reverse();
                    metricsChart.data.labels = chronological.map(item =>
                        new Date(item.created_at).toLocaleTimeString()
                    );
                    metricsChart.data.datasets[0].data = chronological.map(item => item.cpu);
                    metricsChart.data.datasets[1].data = chronological.map(item => item.ram);
                    metricsChart.data.datasets[2].data = chronological.map(item => item.disk);
                    metricsChart.update();

                    const table = document.getElementById("metricsTable");
                    table.innerHTML = metrics.map(item => `
                        <tr>
                            <td>${new Date(item.created_at).toLocaleTimeString()}</td>
                            <td>${item.cpu}%</td>
                            <td>${item.ram}%</td>
                            <td>${item.disk}%</td>
                        </tr>
                    `).join("");
                } catch (error) {
                    document.getElementById("status").textContent = "Offline";
                    document.getElementById("status").className = "value";
                    console.error(error);
                }
            }

            loadMetrics();
            setInterval(loadMetrics, 5000);
        </script>
    </body>
    </html>
    """