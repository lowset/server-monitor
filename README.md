    # Server Monitor

A lightweight server monitoring application built with Python and FastAPI.

The monitoring agent collects CPU, RAM, and disk usage and sends the metrics to a FastAPI backend. The backend stores the data in SQLite and displays it on a live web dashboard.

## Features

- CPU, RAM, and disk monitoring
- FastAPI REST API
- SQLite metric history
- Live dashboard
- Automatic refresh every 5 seconds
- Online/offline status
- Swagger API documentation

## Technologies

- Python
- FastAPI
- SQLite
- psutil
- Requests
- Chart.js

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the backend

```bash
python -m uvicorn backend:app
```

Open:

- Dashboard: `http://127.0.0.1:8000/dashboard`
- API documentation: `http://127.0.0.1:8000/docs`

## Running the agent

Open a second terminal:

```bash
source .venv/bin/activate
python agent.py
```

The agent sends new metrics every few seconds.

## Project structure

```text
server-monitor/
├── agent.py
├── backend.py
├── requirements.txt
├── README.md
└── .gitignore
```