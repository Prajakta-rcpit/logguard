# LogGuard — Automated Log Monitoring & Error Analysis

LogGuard is a small Python + Bash project that scans application log files, summarizes
`ERROR` and `WARNING` entries, and exposes the summary through a Flask REST API.

## Features
- Parses timestamped or plain-text log lines.
- Counts INFO, WARNING, ERROR and other log levels.
- Groups repeated error messages.
- Writes JSON reports.
- Offers a Flask API for retrieving summaries.
- Includes a Bash runner and pytest tests.

## Requirements
- Python 3.9+
- Bash (Linux, macOS, or Git Bash on Windows)

## Setup

```bash
cd logguard
python -m venv .venv
```

Activate the environment:

**Linux/macOS/Git Bash**
```bash
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 1. Analyse a log file

```bash
python logguard.py --file sample_logs/app.log --output reports/report.json
```

Print a readable summary:

```bash
python logguard.py --file sample_logs/app.log
```

## 2. Run with the Bash script

```bash
chmod +x scripts/run_analysis.sh
./scripts/run_analysis.sh sample_logs/app.log
```

The script writes a report under `reports/`.

## 3. Start the REST API

```bash
python app.py
```

The API runs at `http://127.0.0.1:5000`.

Endpoints:
- `GET /health` — health check
- `GET /summary?file=sample_logs/app.log` — summary for a log file
- `GET /errors?file=sample_logs/app.log&limit=10` — latest error entries

Example:

```bash
curl "http://127.0.0.1:5000/summary?file=sample_logs/app.log"
curl "http://127.0.0.1:5000/errors?file=sample_logs/app.log&limit=5"
```

For safety, the API only reads files inside the project directory.

## 4. Run tests

```bash
pytest -v
```

## Example log format

```text
2026-12-02 10:00:00 INFO Application started
2026-12-02 10:01:00 WARNING API response is slow
2026-12-02 10:02:00 ERROR Database connection failed
```

## Project structure

```text
logguard/
├── app.py
├── logguard.py
├── log_analyzer.py
├── requirements.txt
├── sample_logs/
│   └── app.log
├── reports/
│   └── .gitkeep
├── scripts/
│   └── run_analysis.sh
└── tests/
    └── test_log_analyzer.py
```

## Important notes
- This is a learning/demo project. It does not modify source application logs.
- The sample logs are synthetic.
- Do not expose the Flask development server publicly. Use a production WSGI server
  and authentication before deploying a real service.
